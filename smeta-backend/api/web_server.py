import os
for k in ("NO_PROXY", "no_proxy", "HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy"):
    if k in os.environ:
        parts = [p.strip() for p in os.environ[k].split(",") if not p.strip().startswith(":") and "::" not in p]
        os.environ[k] = ",".join(parts)

"""
Веб-версия ENGINEER PRO: API + раздача статики.
Запуск: python web_server.py
или: uvicorn web_server:app --host 0.0.0.0 --port 8000
"""
import base64
import hashlib
import io
import json
import logging
import re
import os
import secrets
import sqlite3
import tempfile
import threading
import time
from contextlib import asynccontextmanager
from datetime import date, datetime, time as dt_time, timedelta
from pathlib import Path
from typing import Annotated, Any, Dict, List, Optional, Tuple

from fastapi import BackgroundTasks, FastAPI, File, Form, HTTPException, Request, UploadFile
from fastapi.concurrency import run_in_threadpool
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, JSONResponse
from PIL import Image
from pydantic import BaseModel, Field

from ai.ai_engine import _format_api_usage_summary, _merge_usage
from core.config import (
    ANALYZE_CACHE_TTL_SECONDS,
    CAD_CONTEXT_MAX_CHARS,
    CORS_ALLOW_CREDENTIALS,
    DAILY_REQUEST_LIMIT,
    ECONOMICS_BUNDLE_MAX_CHARS,
    ECONOMICS_PARAMS_FORM_MAX_CHARS,
    EFFECTIVE_CORS_ALLOWED_ORIGINS,
    EXPOSE_UPLOAD_ERRORS,
    IS_PRODUCTION,
    MAX_PARALLEL_ANALYSES,
    MAX_UPLOAD_BYTES,
    REDIS_URL,
    TECH_CARD_MAX_CHARS,
)
from core.database import load_enterprise_settings_dict
from economics.economics_bundle_prompt import economics_bundle_json_to_prompt
from core.enterprise_settings import EnterpriseSettings, _to_float
from economics.report_economics_unified import enrich_analyze_payload
from core.utils import (
    build_economic_rows_from_report,
    extract_norming_data,
    save_to_excel,
    save_to_tcp,
    save_to_word,
)

from fastapi import FastAPI, Depends, UploadFile, File, HTTPException
from services.smeta_service import SmetaApplicationService, get_smeta_service
from dto.smeta_dto import SmetaAnalyzeResponse

ALLOWED_UPLOAD_EXTENSIONS = {".pdf", ".png", ".jpg", ".jpeg", ".tif", ".tiff"}
ALLOWED_TECH_CARD_EXTENSIONS = {".pdf", ".doc", ".docx", ".txt", ".md"}
ALLOWED_UPLOAD_MIME_TYPES = {
    "application/pdf",
    "image/png",
    "image/jpeg",
    "image/jpg",
    "image/tiff",
}
# Windows/браузеры/прокси часто отдают PDF как «просто бинарник» без application/pdf
LOOSE_UPLOAD_MIME_TYPES = frozenset(
    {
        "application/octet-stream",
        "binary/octet-stream",
        "application/x-download",
    }
)
Image.MAX_IMAGE_PIXELS = 25_000_000
CLARIFY_SESSION_TTL_SECONDS = int(os.getenv("CLARIFY_SESSION_TTL_SECONDS", "3600"))
_analyze_semaphore = threading.BoundedSemaphore(value=max(1, MAX_PARALLEL_ANALYSES))
_clarify_session_lock = threading.Lock()
_clarify_sessions: dict[str, tuple[float, dict[str, Any]]] = {}
_cache_lock = threading.Lock()
_analyze_cache: dict[str, tuple[float, dict[str, Any]]] = {}
_quota_lock = threading.Lock()
_daily_quota_state: dict[str, tuple[str, int]] = {}

try:
    from redis import Redis
except Exception:
    Redis = None

_redis_client = None
if REDIS_URL and Redis is not None:
    try:
        _redis_client = Redis.from_url(REDIS_URL, decode_responses=True)
    except Exception:
        _redis_client = None

def _validate_cors_config() -> None:
    origins = EFFECTIVE_CORS_ALLOWED_ORIGINS
    if any(origin.strip() == "*" for origin in origins):
        raise RuntimeError("CORS '*' запрещен. Укажите явный allowlist доменов.")
    if CORS_ALLOW_CREDENTIALS and any(origin.strip() == "*" for origin in origins):
        raise RuntimeError("CORS_ALLOW_CREDENTIALS=true нельзя использовать с '*' origin.")
    if IS_PRODUCTION:
        if not origins:
            raise RuntimeError(
                "В production нужно задать PRODUCTION_CORS_ALLOWED_ORIGINS (через запятую)."
            )
        for origin in origins:
            low = origin.lower()
            if "localhost" in low or "127.0.0.1" in low:
                raise RuntimeError(
                    f"В production запрещен локальный CORS origin: {origin}"
                )


def _startup_validate_security_config() -> None:
    _validate_cors_config()


def _shutdown_release_resources() -> None:
    global _engine
    # Redis client cleanup for graceful shutdown (when runtime supports it).
    if _redis_client is not None:
        try:
            _redis_client.close()
        except Exception:
            pass
        try:
            _redis_client.connection_pool.disconnect()
        except Exception:
            pass
    # Drop lazy singleton reference to allow GC and cleaner restarts.
    _engine = None


@asynccontextmanager
async def app_lifespan(_app: FastAPI):
    _startup_validate_security_config()
    yield
    _shutdown_release_resources()


app = FastAPI(title="Мгновенная смета Web", lifespan=app_lifespan)
if EFFECTIVE_CORS_ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=EFFECTIVE_CORS_ALLOWED_ORIGINS,
        allow_credentials=CORS_ALLOW_CREDENTIALS,
        allow_methods=["GET", "POST", "OPTIONS"],
        allow_headers=["Content-Type"],
    )


def _extract_material_lines_from_economics(economics_params: Optional[str]) -> Tuple[List[str], Optional[float]]:
    """Извлекает пользовательские цены на материалы из JSON economics_params."""
    if not economics_params or not str(economics_params).strip():
        return [], None
    try:
        data = json.loads(str(economics_params))
    except Exception:
        return [], None
    if not isinstance(data, dict):
        return [], None
    tables = data.get("tables")
    if not isinstance(tables, dict):
        return [], None
    mats = tables.get("materials")
    if not isinstance(mats, dict):
        return [], None

    lines: List[str] = []
    first_price: Optional[float] = None
    all_rows: List[Dict[str, Any]] = []
    f4 = mats.get("form4")
    if isinstance(f4, dict):
        all_rows.extend(f4.get("section1") or [])
        all_rows.extend(f4.get("section2") or [])
    all_rows.extend(mats.get("form5") or [])
    all_rows.extend(mats.get("form6") or [])

    for r in all_rows:
        if not isinstance(r, dict):
            continue
        name = str(r.get("name") or "").strip()
        price_str = str(r.get("price") or "").strip()
        unit = str(r.get("unit") or "кг").strip() or "кг"
        if name and price_str:
            try:
                p_val = float(price_str.replace(",", ".").replace(" ", ""))
                if p_val > 0:
                    lines.append(f"{name}: {p_val:.2f} руб/{unit}")
                    if first_price is None:
                        first_price = p_val
            except ValueError:
                lines.append(f"{name}: {price_str} руб/{unit}")
    return lines, first_price


def detect_suggested_tech_process(
    drawing_raw: Optional[bytes] = None,
    filename: Optional[str] = None,
    stage1_text: Optional[str] = None,
) -> dict[str, str]:
    """Автоматическое определение рекомендуемого технологического процесса по чертежу."""
    fname = (filename or "").lower()
    s1 = (stage1_text or "").lower()
    pdf_meta = {}
    if drawing_raw and fname.endswith(".pdf"):
        try:
            from core.utils import extract_pdf_drawing_meta
            pdf_meta = extract_pdf_drawing_meta(drawing_raw) or {}
        except Exception:
            pdf_meta = {}

    part_name = str(pdf_meta.get("part_name") or "").lower()
    designation = str(pdf_meta.get("designation") or "").lower()
    material = str(pdf_meta.get("material") or "").lower()

    # 1. Признаки сборочного чертежа
    is_assembly = (
        "сб" in designation.split()
        or designation.endswith("сб")
        or "сборочн" in part_name
        or "узел" in part_name
        or "сварка" in part_name
        or "сборочный чертеж" in s1
        or "сборка и сварка" in s1
        or "сварной узел" in s1
    )
    if is_assembly:
        return {
            "code": "assembly_welding",
            "name": "2. Сборочный чертеж + сварка/сборка",
            "reason": "По чертежу обнаружен сборочный чертеж / сварная конструкция (обозначение СБ или наличие сборочных единиц).",
        }

    # 2. Признаки листовой детали (лазерная / плазменная резка)
    laser_keywords_mat = [
        "лист", "гост 19903", "гост 19904", "гост 16523", "гост 5582", "гост 7350",
        "гост 21631", "гост 17066", "гост 14637", "б-пн", "s=", "толщина", "раскрой"
    ]
    laser_keywords_name = [
        "пластина", "кронштейн", "планка", "панель", "косынка", "крышка",
        "прокладка", "экран", "шайба листовая", "заслонка", "накладка"
    ]
    laser_keywords_s1 = [
        "лазерн", "плазменн", "листовой прокат", "листовой металл",
        "раскрой листа", "контур резки", "гибка листа", "вырезка",
        "laser", "sheet", "plasma"
    ]

    is_laser = (
        any(k in material for k in laser_keywords_mat)
        or any(k in part_name for k in laser_keywords_name)
        or any(k in s1 for k in laser_keywords_s1)
    )

    if is_laser:
        reason_parts = []
        if any(k in material for k in laser_keywords_mat):
            reason_parts.append(f"материал: {pdf_meta.get('material') or 'листовой прокат'}")
        if any(k in part_name for k in laser_keywords_name):
            reason_parts.append(f"наименование: {pdf_meta.get('part_name') or 'листовая деталь'}")
        if not reason_parts and any(k in s1 for k in laser_keywords_s1):
            reason_parts.append("обнаружен плоский контур реза")
        
        detail_reason = f"По чертежу обнаружена листовая деталь ({', '.join(reason_parts) if reason_parts else 'листовой раскрой'}). Рекомендуется лазерная / плазменная резка."
        return {
            "code": "laser",
            "name": "3. Лазерная / плазменная резка",
            "reason": detail_reason,
        }

    # 3. Механическая обработка (точение / фрезерование)
    metal_reason = "По чертежу обнаружена деталь, требующая механической обработки со снятием стружки (точение / фрезерование / растачивание)."
    if part_name:
        metal_reason = f"По чертежу детали «{pdf_meta.get('part_name')}» требуется механическая обработка со снятием стружки (точение / фрезерование)."

    return {
        "code": "metal",
        "name": "1. Механическая обработка (токарная, фрезерная и др.)",
        "reason": metal_reason,
    }


def _prepend_tech_process_instruction(tech_process: str, econ_prompt: str) -> str:
    """Добавляет в начало промпта профильную технологическую инструкцию без смешения режимов."""
    tp = (tech_process or "auto").strip().lower()
    if tp == "assembly_welding":
        prefix = (
            "ТЕХНОЛОГИЧЕСКИЙ ПРОЦЕСС: СБОРКА И СВАРКА МЕТАЛЛОКОНСТРУКЦИЙ.\n"
            "ВНИМАНИЕ: Выполняется анализ сборочного чертежа металлоконструкции.\n"
            "ОБЯЗАТЕЛЬНО:\n"
            "- Определи входящие детали по сборочному чертежу и спецификации (если приложена).\n"
            "- Маршрут должен быть сфокусирован на сборочно-сварочных операциях, контроле геометрических размеров, плоскостности и сварных швов (например, по ГОСТ 14771-76 или ГОСТ 5264-80).\n"
            "- Укажи технологическую последовательность: заготовка/раскрой деталей узла, сборка в кондукторе, прихватка, сварка швов, зачистка брызг и шлака, контроль ОТК, покраска/грунтование (только при наличии требования на чертеже).\n\n"
        )
    elif tp == "laser":
        prefix = (
            "ТЕХНОЛОГИЧЕСКИЙ ПРОЦЕСС: ЛИСТОВАЯ ОБРАБОТКА / ЛАЗЕРНАЯ РЕЗКА (раскрой листового/трубного проката, гибка).\n"
            "ВНИМАНИЕ: СТРОГО ЗАПРЕЩЕНО заменять лазерную резку на фрезерную обработку! Деталь изготавливается раскроем листа (лазер/гидроабразив/плазма), а НЕ длительным фрезерованием!\n"
            "ИНСТРУКЦИЯ ДЛЯ АНАЛИЗА ЧЕРТЕЖА ЛИСТОВОЙ ДЕТАЛИ:\n"
            "1. Определи тип детали по чертежу (плоская листовая деталь, согнутая деталь, сварной узел из листа, труба).\n"
            "2. Найди в основной надписи чертежа (штампе) марку материала, стандарт сортамента (Лист ГОСТ 19903 / 21631 и др.), стандарт материала и толщину листа S (мм).\n"
            "3. Оцени периметр резки внешнего и внутренних контуров L (в метрах) и количество врезок N (отверстий). Подбери реалистичную скорость лазерной резки V (м/мин) и время врезки t_вр (сек) по толщине S (для листа 1-2 мм V=4.0-6.0 м/мин; 3-4 мм V=2.5-3.5 м/мин; 5-6 мм V=1.5-2.5 м/мин; 8-10 мм V=1.0-1.6 м/мин).\n"
            "4. Рассчитай основное машинное время резки To = (L_контура / V) + (N_врезок * t_вр / 60). Для небольших пластин (до 150 мм) To обычно составляет 0.2–1.0 мин + слесарная зачистка кромок/фасок 1–3 мин!\n"
            "5. Проверь наличие гибочных операций (линий гиба) и сварки; если их нет — не добавляй их.\n"
            "6. В разделе НАИМЕНОВАНИЕ выведи точное название и шифр детали из штампа.\n"
            "7. В разделе ТПКО укажи марку материала, стандарт сортамента, стандарт материала, механические свойства и термообработку/покрытия (покрытия ТОЛЬКО если они прямо указаны на чертеже!).\n"
            "8. В разделе ЗАГОТОВКА обязательно используй метки 'ГОСТ сортамента:' и 'ГОСТ материала:', указав стандарты из чертежа.\n"
            "9. В разделе ОБОРУДОВАНИЕ И ИНСТРУМЕНТ укажи: Оптоволоконный станок лазерной резки с ЧПУ, сопло лазерной головки, защитное оптическое стекло, вспомогательный газ (N2 или O2). ЗАПРЕЩЕНО указывать фрезерные центры и фрезы для операции раскроя листа!\n"
            "10. В разделе РЕЖИМЫ РЕЗАНИЯ укажи параметры лазерной резки: Мощность лазера (кВт), Скорость резки (м/мин), Давление газа (бар), Диаметр сопла (мм), Время врезки (сек).\n"
            "11. В разделе НОРМИРОВАНИЕ ВРЕМЕНИ рассчитай реалистичные To, Tv, Tpz, Тшт для каждой операции (лазерная резка, слесарная зачистка/галтовка, контроль ОТК и др.).\n"
            "12. В разделе ЭКОНОМИЧЕСКИЙ РАСЧЕТ рассчитай себестоимость ОДНОЙ детали: определи точную массу детали Мдет (из графы 5 штампа). Для фигурной листовой детали заготовку Мзаг оцени по габаритному прямоугольнику раскроя (L+5 мм)*(B+5 мм)*S*rho (КИМ 0.35-0.75, для простой прямоугольной детали КИМ=0.80) БЕЗ округления до целых! Расходники/сопло для короткой лазерной резки (< 5 мин) оценивай реалистично (5–30 руб/дет.), НЕ ставь фиктивные УЗК, Хим.Окс или деревянный ложемент, если их нет на чертеже!\n\n"
        )
    elif tp == "metal":
        prefix = (
            "ТЕХНОЛОГИЧЕСКИЙ ПРОЦЕСС: МЕХАНИЧЕСКАЯ ОБРАБОТКА (точение, растачивание, фрезерование, сверление).\n"
            "ОБЯЗАТЕЛЬНЫЙ РАСЧЕТ ГЛУБИНЫ СРЕЗА И ТЕХНОЛОГИЧЕСКИХ ПАРАМЕТРОВ:\n"
            "1. Для каждого обрабатываемого диаметра и поверхности определи общий припуск на сторону Delta = (Dзаг - dдет)/2 для наружного точения или Delta = (dотв - dпред)/2 для расточки.\n"
            "2. Назначь допустимую глубину среза за рабочий проход ap: для алюминиевых сплавов (Д16Т, АД31) черновой ap = 2.0-3.0 мм, чистовой ap = 0.3-0.5 мм; для стали черновой ap = 2.0-2.5 мм, чистовой ap = 0.3-0.5 мм.\n"
            "3. Рассчитай точное количество рабочих проходов: i = ceil(Delta / ap). Категорически запрещено считать съем глубокого припуска за 1 проход!\n"
            "4. Машинное время To пропорционально числу проходов: To = i * L_обр / (n * f) — но строго пропорционально реальным размерам и допускам чертежа (если допуск H12/h12 и Ra 6.3, не завышай время чистовых проходов!).\n"
            "5. В разделах РЕЖИМЫ РЕЗАНИЯ и НОРМИРОВАНИЕ ВРЕМЕНИ приведи расчеты Delta, ap, i, f, Vc, To и реалистичного штучного времени Тшт.\n\n"
        )
    else:
        prefix = (
            "ТЕХНОЛОГИЧЕСКИЙ ПРОЦЕСС: АВТОМАТИЧЕСКОЕ ОПРЕДЕЛЕНИЕ ПО ЧЕРТЕЖУ.\n"
            "ПЕРВЫМ ДЕЛОМ ОПРЕДЕЛИ ТИП ЗАГОТОВКИ И ТЕХНОЛОГИИ ИЗ ОСНОВНОЙ НАДПИСИ И ГЕОМЕТРИИ:\n"
            "- Если в материале указан ЛИСТ / ПОЛОСА (например, 'Лист АД31...', 'Лист ГОСТ 19903...', толщина s...) и деталь плоская 2D или гнутая: выбери ЛИСТОВУЮ ОБРАБОТКУ (лазерная/гидроабразивная резка листа + слесарная зачистка кромок/фасок и гибка при наличии), НЕ считай её многоустановочной фрезеровкой! Считай To по периметру реза и толщине листа S, заготовку Мзаг — по габариту раскроя с припуском.\n"
            "- Если чертёж сборочный (СБ, несколько позиций, сварные швы): выбери СБОРОЧНО-СВАРОЧНЫЙ маршрут.\n"
            "- Если заготовка объёмная (круг, пруток, поковка, плита с 3D-обработкой, резьбами, посадками): выбери МЕХАНИЧЕСКУЮ ОБРАБОТКУ (точение/фрезерование) с расчётом припусков Delta, числа проходов i и адекватного Тшт.\n\n"
        )
    return prefix + econ_prompt

def _extract_first_material_price(text: Optional[str]) -> Optional[float]:
    if not text:
        return None
    for line in str(text).splitlines():
        line = line.strip()
        if not line:
            continue
        parts = line.split("\t") if "\t" in line else line.split(";")
        if len(parts) >= 2:
            price_str = ""
            if parts[0].isdigit() and len(parts) >= 5 and parts[4]:
                price_str = parts[4]
            elif parts[0].isdigit() and len(parts) >= 4 and parts[3]:
                price_str = parts[3]
            elif len(parts) >= 2:
                price_str = parts[1]
            val = _to_float(price_str)
            if val is not None and val > 0:
                return val
        elif ":" in line:
            after_colon = line.split(":", 1)[1]
            val = _to_float(after_colon.replace("руб./кг", "").replace("руб/кг", "").replace("руб", ""))
            if val is not None and val > 0:
                return val
    return None


def _merge_enterprise_settings_from_json(
    client_json: Optional[str],
    economics_params: Optional[str] = None,
) -> EnterpriseSettings:
    base = load_enterprise_settings_dict()
    if client_json:
        try:
            client = json.loads(client_json)
            if isinstance(client, dict):
                for k, v in client.items():
                    if v is not None and str(v).strip() != "":
                        base[k] = v
        except json.JSONDecodeError:
            pass

    if economics_params:
        eco_lines, eco_first_price = _extract_material_lines_from_economics(economics_params)
        if eco_lines:
            existing_text = str(base.get("material_prices_text") or "").strip()
            if existing_text:
                cleaned_existing = "\n".join(
                    l for l in existing_text.splitlines()
                    if not (("628" in l or "180" in l) and ("демо" in l.lower() or "demo" in l.lower() or l.strip() == "1\tСталь 45\tкг\t1\t628" or l.strip() == "Сталь 45: 628 руб/кг" or l.strip() == "Сталь 45: 628.00 руб/кг" or l.strip() == "Сталь ХВГ: 628 руб/кг"))
                )
            else:
                cleaned_existing = ""
            combined = "\n".join(eco_lines)
            if cleaned_existing:
                combined = combined + "\n" + cleaned_existing
            base["material_prices_text"] = combined

        if eco_first_price is not None:
            cur_def = base.get("default_material_price_per_kg")
            if not cur_def or str(cur_def).strip() in ("628", "180", "628.0", "180.0"):
                base["default_material_price_per_kg"] = eco_first_price

    first_mat_price = _extract_first_material_price(base.get("material_prices_text"))
    if first_mat_price is not None:
        cur_def = base.get("default_material_price_per_kg")
        if not cur_def or str(cur_def).strip() in ("628", "180", "628.0", "180.0"):
            base["default_material_price_per_kg"] = first_mat_price

    return EnterpriseSettings.from_dict(base)


def _merge_enterprise_settings_from_dict(
    data: Optional[Dict[str, Any]],
    economics_params: Optional[str] = None,
) -> EnterpriseSettings:
    base = load_enterprise_settings_dict()
    if data:
        for k, v in data.items():
            if v is not None and str(v).strip() != "":
                base[k] = v

    if economics_params:
        eco_lines, eco_first_price = _extract_material_lines_from_economics(economics_params)
        if eco_lines:
            existing_text = str(base.get("material_prices_text") or "").strip()
            if existing_text:
                cleaned_existing = "\n".join(
                    l for l in existing_text.splitlines()
                    if "628" not in l and "ХВГ" not in l
                )
            else:
                cleaned_existing = ""
            combined = "\n".join(eco_lines)
            if cleaned_existing:
                combined = combined + "\n" + cleaned_existing
            base["material_prices_text"] = combined

        if eco_first_price is not None:
            cur_def = base.get("default_material_price_per_kg")
            if not cur_def or str(cur_def).strip() in ("628", "180", "628.0", "180.0"):
                base["default_material_price_per_kg"] = eco_first_price

    return EnterpriseSettings.from_dict(base)


def _extract_textual_description_from_cad_json(cad_context_full: str) -> str:
    """Текст generate_description из demo DWG: корень JSON — поле textual_description."""
    raw = (cad_context_full or "").strip()
    if not raw:
        return ""
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        return ""
    if not isinstance(obj, dict):
        return ""
    td = str(obj.get("textual_description") or "").strip()
    return td if len(td) > 80 else ""


def _cad_ai_summary_incomplete(text: str) -> bool:
    """Слишком короткий или без ключевых разделов — типичный обрыв ответа модели."""
    raw = (text or "").strip()
    if len(raw) < 650:
        return True
    if not re.search(r"3\.\s*ЗАГОТОВКА", raw, re.IGNORECASE):
        return True
    snippet = raw[:2400].lower()
    if "марка стали" not in snippet:
        return True
    return False


async def _attach_cad_ai_report(out: Dict[str, Any], cad_context_full: str) -> None:
    """Дополнительный LLM-запрос: связный текст вкладки CAD по полному JSON/тексту парсера DWG."""
    raw = (cad_context_full or "").strip()
    if not raw:
        out["cad_ai_report"] = ""
        return
    try:
        text, u_cad, m_cad = await run_in_threadpool(get_engine().generate_cad_ai_summary, cad_context_full)
        if _cad_ai_summary_incomplete(text):
            fb = _extract_textual_description_from_cad_json(raw)
            if fb:
                text = (
                    "ИИ-сводка по CAD получилась неполной (часто из-за лимита ответа модели или сбоя шлюза). "
                    "Ниже — полный текст локального парсера DWG (поле textual_description в JSON).\n\n"
                    "---\n\n"
                    + fb
                )
            else:
                text = (
                    (text or "").strip()
                    + "\n\n---\n\nВнимание: ИИ-сводка выглядит неполной, а textual_description в переданном JSON "
                    "не найден — проверьте ответ модели, переменную CAD_AI_SUMMARY_MAX_OUTPUT_TOKENS или повторите анализ."
                ).strip()
        out["cad_ai_report"] = text
        api = dict(out.get("api_usage") or {})
        usage_prev = api.get("usage") or {}
        merged = _merge_usage(usage_prev, u_cad)
        api["usage"] = merged
        api["cad_summary_model"] = m_cad
        prev_summary = str(api.get("summary_ru") or "").strip()
        cad_line = _format_api_usage_summary(u_cad, m_cad)
        api["summary_ru"] = (prev_summary + (" · " if prev_summary else "") + "CAD summary: " + cad_line).strip()
        out["api_usage"] = api
    except Exception:
        _log.exception("cad_ai_summary failed")
        out["cad_ai_report"] = (
            "Не удалось сформировать ИИ-описание по данным DWG. Остаётся текст локального CAD-парсера; повторите анализ позже."
        )


def _bytes_looks_like_pdf(data: bytes) -> bool:
    if not data:
        return False
    window = data[: min(len(data), 65536)]
    if window[:1024].lstrip(b"\xef\xbb\xbf \t\r\n\x00").startswith(b"%PDF"):
        return True
    return b"%PDF" in window


def _upload_open_http_exception(exc: BaseException) -> HTTPException:
    if EXPOSE_UPLOAD_ERRORS:
        msg = str(exc).strip() or type(exc).__name__
        if len(msg) > 480:
            msg = msg[:477] + "..."
        detail = f"Не удалось открыть файл: {msg}"
    else:
        detail = "Не удалось открыть файл"
    return HTTPException(status_code=400, detail=detail)


def _validate_upload(request: Request, file: UploadFile, raw: bytes) -> None:
    content_length = request.headers.get("content-length")
    if content_length:
        try:
            if int(content_length) > MAX_UPLOAD_BYTES:
                raise HTTPException(413, f"Файл слишком большой. Максимум: {MAX_UPLOAD_BYTES} байт")
        except ValueError:
            pass
    ext = Path((file.filename or "").lower()).suffix
    if ext not in ALLOWED_UPLOAD_EXTENSIONS:
        raise HTTPException(400, "Недопустимый тип файла")
    ct = (file.content_type or "").split(";", 1)[0].strip().lower()
    if ct and ct not in ALLOWED_UPLOAD_MIME_TYPES and ct not in LOOSE_UPLOAD_MIME_TYPES:
        raise HTTPException(400, "Недопустимый MIME-тип файла")
    if ext == ".pdf" and not _bytes_looks_like_pdf(raw):
        raise HTTPException(400, "Файл не распознан как PDF (нет сигнатуры %PDF).")
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"Файл слишком большой. Максимум: {MAX_UPLOAD_BYTES} байт")


def _validate_tech_card(file: UploadFile, raw: bytes) -> None:
    ext = Path((file.filename or "").lower()).suffix
    if ext not in ALLOWED_TECH_CARD_EXTENSIONS:
        raise HTTPException(
            400,
            "Недопустимый тип файла технологической карты. Разрешены: PDF, DOC, DOCX, TXT, MD.",
        )
    if len(raw) > MAX_UPLOAD_BYTES:
        raise HTTPException(413, f"Файл технологической карты слишком большой. Максимум: {MAX_UPLOAD_BYTES} байт")


BACKEND_CACHE_DB_PATH = Path(__file__).resolve().parent / "storage" / "backend_analyze_cache.sqlite3"


def _init_backend_cache_db() -> None:
    BACKEND_CACHE_DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(BACKEND_CACHE_DB_PATH) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS backend_analyze_cache (
                cache_key TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_backend_cache_created ON backend_analyze_cache(created_at)")


def _normalize_json_for_cache(val: Optional[str]) -> str:
    if not val or not str(val).strip():
        return ""
    s = str(val).strip()
    try:
        obj = json.loads(s)
        return json.dumps(obj, sort_keys=True, ensure_ascii=False)
    except Exception:
        return s


def _cache_key_for_payload(
    raw: bytes,
    enterprise_settings: Optional[str],
    tech_raw: Optional[bytes] = None,
    clarification_answers: Optional[List[str]] = None,
    cad_context: Optional[str] = None,
    economics_params: Optional[str] = None,
    tech_process: Optional[str] = None,
    assembly_parts_raw: Optional[List[bytes]] = None,
    assembly_spec_raw: Optional[bytes] = None,
) -> str:
    norm_ent = _normalize_json_for_cache(enterprise_settings)
    norm_econ = _normalize_json_for_cache(economics_params)
    payload = raw + b"|" + norm_ent.encode("utf-8")
    if tech_raw:
        payload += b"|tech:" + tech_raw
    answers = clarification_answers if clarification_answers is not None else []
    payload += b"|ans:" + json.dumps(answers, ensure_ascii=False).encode("utf-8")
    payload += b"|cad:" + (cad_context or "").strip().encode("utf-8")
    payload += b"|econ:" + norm_econ.encode("utf-8")
    if tech_process:
        payload += b"|proc:" + tech_process.strip().lower().encode("utf-8")
    payload += (
        f"|llm:{os.getenv('MODEL_PRIMARY', '')}:{os.getenv('MODEL_VISION', '')}:{os.getenv('BASE_URL', '')}".encode("utf-8")
    )
    if assembly_parts_raw:
        for pr in assembly_parts_raw:
            payload += b"|part:" + pr
    if assembly_spec_raw:
        payload += b"|spec:" + assembly_spec_raw
    return "analyze:" + hashlib.sha256(payload).hexdigest()


def _economics_form_to_prompt(raw: Optional[str]) -> str:
    if not raw or not str(raw).strip():
        return ""
    s = str(raw).strip()
    if len(s) > ECONOMICS_PARAMS_FORM_MAX_CHARS:
        s = s[:ECONOMICS_PARAMS_FORM_MAX_CHARS]
    return economics_bundle_json_to_prompt(s, ECONOMICS_BUNDLE_MAX_CHARS)


def _clarify_session_put(session_id: str, data: dict[str, Any]) -> None:
    with _clarify_session_lock:
        _clarify_sessions[session_id] = (time.time() + CLARIFY_SESSION_TTL_SECONDS, data)


def _clarify_session_pop(session_id: str) -> Optional[dict[str, Any]]:
    with _clarify_session_lock:
        item = _clarify_sessions.pop(session_id, None)
    if not item:
        return None
    expires_at, payload = item
    if expires_at <= time.time():
        return None
    return payload


def _cache_get(cache_key: str) -> Optional[dict[str, Any]]:
    if _redis_client is not None:
        try:
            payload = _redis_client.get(cache_key)
            if payload:
                cached = json.loads(payload)
                if isinstance(cached, dict):
                    return cached
        except Exception:
            pass
    with _cache_lock:
        item = _analyze_cache.get(cache_key)
        if item:
            expires_at, payload = item
            if expires_at > time.time():
                return payload
            else:
                _analyze_cache.pop(cache_key, None)

    try:
        _init_backend_cache_db()
        with sqlite3.connect(BACKEND_CACHE_DB_PATH) as conn:
            row = conn.execute(
                "SELECT payload_json FROM backend_analyze_cache WHERE cache_key = ?",
                (cache_key,),
            ).fetchone()
            if row:
                cached = json.loads(row[0])
                if isinstance(cached, dict):
                    with _cache_lock:
                        _analyze_cache[cache_key] = (time.time() + ANALYZE_CACHE_TTL_SECONDS, cached)
                    return cached
    except Exception as e:
        _log.warning(f"Backend cache SQLite read failed: {e}")

    return None


def _cache_set(cache_key: str, payload: dict[str, Any]) -> None:
    if _redis_client is not None:
        try:
            _redis_client.setex(cache_key, ANALYZE_CACHE_TTL_SECONDS, json.dumps(payload, ensure_ascii=False))
        except Exception:
            pass
    with _cache_lock:
        _analyze_cache[cache_key] = (time.time() + ANALYZE_CACHE_TTL_SECONDS, payload)

    try:
        _init_backend_cache_db()
        payload_str = json.dumps(payload, ensure_ascii=False)
        with sqlite3.connect(BACKEND_CACHE_DB_PATH) as conn:
            conn.execute(
                """
                INSERT OR REPLACE INTO backend_analyze_cache (cache_key, payload_json, created_at)
                VALUES (?, ?, datetime('now'))
                """,
                (cache_key, payload_str),
            )
    except Exception as e:
        _log.warning(f"Backend cache SQLite write failed: {e}")


def _consume_daily_quota(client_ip: str) -> bool:
    today = date.today()
    key_hash = hashlib.sha256(client_ip.encode("utf-8")).hexdigest()[:16]
    redis_key = f"quota:daily:{key_hash}:{today.isoformat()}"
    if _redis_client is not None:
        try:
            current = int(_redis_client.incr(redis_key))
            if current == 1:
                tomorrow = today + timedelta(days=1)
                next_midnight = datetime.combine(tomorrow, dt_time.min)
                ttl_seconds = max(60, int((next_midnight - datetime.now()).total_seconds()) + 60)
                _redis_client.expire(redis_key, ttl_seconds)
            return current <= DAILY_REQUEST_LIMIT
        except Exception:
            pass

    today_key = today.isoformat()
    with _quota_lock:
        day_key, current_count = _daily_quota_state.get(client_ip, (today_key, 0))
        if day_key != today_key:
            day_key, current_count = today_key, 0
        if current_count >= DAILY_REQUEST_LIMIT:
            _daily_quota_state[client_ip] = (day_key, current_count)
            return False
        _daily_quota_state[client_ip] = (day_key, current_count + 1)
    return True


_engine: Optional[Any] = None


def get_engine() -> Any:
    """Ленивый импорт AIEngine — ускоряет cold start на Vercel (главная без ИИ)."""
    global _engine
    if _engine is None:
        from ai.ai_engine import AIEngine

        _engine = AIEngine()
    return _engine


_log = logging.getLogger(__name__)


def load_image_from_bytes(filename: str, data: bytes) -> Image.Image:
    name = (filename or "").lower()
    if not name.endswith(".pdf"):
        return Image.open(io.BytesIO(data)).convert("RGB")

    fitz_err = None
    try:
        import fitz  # PyMuPDF

        doc = fitz.open(stream=data, filetype="pdf")
        try:
            if doc.page_count < 1:
                raise RuntimeError("В файле нет страниц PDF")

            encrypted = bool(getattr(doc, "is_encrypted", False) or getattr(doc, "needs_pass", False))
            if encrypted:
                if not doc.authenticate(""):
                    raise RuntimeError(
                        "PDF защищён паролем. Сохраните копию без пароля или разрешите открытие пустым паролем."
                    )

            page = doc.load_page(0)
            pixmap = None
            last_err: BaseException | None = None
            for zoom in (3.0, 2.0, 1.0):
                try:
                    pixmap = page.get_pixmap(matrix=fitz.Matrix(zoom, zoom), alpha=False)
                    break
                except Exception as e:
                    last_err = e
            if pixmap is not None:
                return Image.open(io.BytesIO(pixmap.tobytes("png"))).convert("RGB")
        finally:
            doc.close()
    except Exception as e:
        fitz_err = e
        _log.warning("PyMuPDF не смог открыть PDF (%s). Пробуем pypdfium2...", e)

    # Запасной рендерер через pypdfium2 (работает без внешних VC++ библиотек)
    try:
        import pypdfium2

        pdf = pypdfium2.PdfDocument(data)
        if len(pdf) < 1:
            raise RuntimeError("В файле нет страниц PDF")
        page = pdf[0]
        pil_img = page.render(scale=2.0).to_pil()
        return pil_img.convert("RGB")
    except Exception as pdfium_err:
        _log.error("pypdfium2 также не смог открыть PDF: %s", pdfium_err)
        raise RuntimeError(
            f"Не удалось открыть PDF: ошибка PyMuPDF ({fitz_err}) и ошибка pypdfium2 ({pdfium_err}). "
            "На Windows Server убедитесь в установке «Microsoft Visual C++ Redistributable» (x64)."
        ) from pdfium_err


def preview_png_base64(image: Image.Image, max_side: int = 960) -> str:
    prev = image.copy()
    prev.thumbnail((max_side, max_side))
    buf = io.BytesIO()
    prev.save(buf, format="PNG", optimize=True)
    return base64.b64encode(buf.getvalue()).decode("ascii")


def _safe_unlink(path: str) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass


class WordExportBody(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    image_base64: Optional[str] = None


class TcpExportBody(BaseModel):
    """ТКП в DOCX по данным разбора КД на изделие (без описания ПО)."""

    content: str = Field(..., min_length=1)
    image_base64: Optional[str] = None
    recipient_name: Optional[str] = ""
    outgoing_number: Optional[str] = ""
    outgoing_date: Optional[str] = ""
    drawing_filename: Optional[str] = ""
    supplier_line: Optional[str] = None
    commercial_rows: Optional[List[List[str]]] = None


class ExcelExportBody(BaseModel):
    """Либо готовые строки, либо полный текст отчёта для авторазбора (как в десктопе)."""
    rows: Optional[List[Dict[str, Any]]] = None
    content: Optional[str] = None


class NormExportBody(BaseModel):
    content: str = Field(..., min_length=1)
    enterprise_settings: Optional[Dict[str, Any]] = None


class PlannedCalcGenerateBody(BaseModel):
    """Текст отчёта ИИ и единый снимок экономики для согласованной плановой калькуляции."""

    content: str = Field(..., min_length=20, max_length=200_000)
    economics_snapshot: Optional[Dict[str, Any]] = None
    enterprise_settings: Optional[Dict[str, Any]] = None
    economics_params: Optional[str] = None


class PlannedCalcExportBody(BaseModel):
    planned_calc: Dict[str, Any]


class PlannedCalcPreviewBody(BaseModel):
    """Экономические параметры формы (JSON v3) для предпросмотра без ИИ."""

    economics_params: str = Field(..., min_length=2, max_length=500_000)


class AnalyzeCompleteBody(BaseModel):
    session_id: str = Field(..., min_length=8, max_length=256)
    answers: List[str] = Field(default_factory=list)
    batch_size: Optional[int] = Field(default=None, ge=1)
    series_size: Optional[int] = Field(default=None, ge=1)
    tech_process: Optional[str] = Field(default=None)


@app.post("/api/preview")
async def api_preview(request: Request, file: UploadFile = File(...)) -> JSONResponse:
    """Первая страница PDF / растр в PNG для браузера (без вызова ИИ)."""
    if not file.filename:
        raise HTTPException(400, "Имя файла не указано")
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Пустой файл")
    _validate_upload(request, file, raw)
    try:
        image = await run_in_threadpool(load_image_from_bytes, file.filename, raw)
        preview_b64 = await run_in_threadpool(preview_png_base64, image)
    except Exception as e:
        _log.exception("api_preview: не удалось открыть файл")
        raise _upload_open_http_exception(e) from e
    return JSONResponse(
        {
            "ok": True,
            "filename": file.filename,
            "preview_png_base64": preview_b64,
        }
    )


@app.post("/api/analyze")
async def api_analyze(
    request: Request,
    file: UploadFile = File(...),
    tech_card: Annotated[Optional[UploadFile], File()] = None,
    enterprise_settings: Optional[str] = Form(None),
    user_clarifications: Optional[str] = Form(None),
    cad_context: Optional[str] = Form(None),
    economics_params: Optional[str] = Form(None),
    tech_process: Optional[str] = Form(None),
    assembly_parts: List[UploadFile] = File(default=[]),
    assembly_spec: Optional[UploadFile] = File(None),
    service: SmetaApplicationService = Depends(get_smeta_service)
) -> JSONResponse:
    
    client_ip = request.client.host if request.client else "unknown"
    if not _consume_daily_quota(client_ip):
        return JSONResponse(
            status_code=429,
            content={
                "ok": False,
                "error_code": "DAILY_LIMIT_EXCEEDED",
                "detail": f"Дневной лимит запросов исчерпан ({DAILY_REQUEST_LIMIT}). Лимит сбрасывается в 00:00.",
            },
        )
    if not file.filename:
        raise HTTPException(400, "Имя файла не указано")
    raw = await file.read()
    if not raw:
        raise HTTPException(400, "Пустой файл")
    _validate_upload(request, file, raw)

    tech_raw: Optional[bytes] = None
    tech_text: Optional[str] = None
    tech_card_attached = False

    if tech_card is not None and (tech_card.filename or "").strip():
        tech_raw = await tech_card.read()
        if not tech_raw:
            raise HTTPException(400, "Пустой файл технологической карты")
        _validate_tech_card(tech_card, tech_raw)
        from ai.tech_card_extract import extract_tech_card_text

        tech_text = await run_in_threadpool(extract_tech_card_text, tech_card.filename, tech_raw)
        if len((tech_text or "").strip()) < 30:
            raise HTTPException(
                400,
                "Не удалось извлечь текст из технологической карты. Загрузите PDF или DOCX с текстовым слоем, либо TXT. "
                "Для .doc нужен Microsoft Word (Windows) или LibreOffice (команда soffice в PATH).",
            )
        tech_card_attached = True
        if len(tech_text) > TECH_CARD_MAX_CHARS:
            tech_text = (
                tech_text[:TECH_CARD_MAX_CHARS]
                + "\n\n[... фрагмент технологической карты обрезан по лимиту TECH_CARD_MAX_CHARS ...]"
            )

    # Read assembly parts
    parts_images = []
    assembly_parts_raw = []
    if assembly_parts:
        for ap in assembly_parts:
            ap_raw = await ap.read()
            if ap_raw and (ap.filename or "").strip():
                try:
                    img = await run_in_threadpool(load_image_from_bytes, ap.filename, ap_raw)
                    parts_images.append((ap.filename, img))
                    assembly_parts_raw.append(ap_raw)
                except Exception as e:
                    _log.warning(f"api_analyze: failed to load assembly part {ap.filename}: {e}")

    # Read assembly spec
    spec_image = None
    assembly_spec_raw = None
    if assembly_spec is not None:
        s_raw = await assembly_spec.read()
        if s_raw and (assembly_spec.filename or "").strip():
            try:
                spec_image = await run_in_threadpool(load_image_from_bytes, assembly_spec.filename, s_raw)
                assembly_spec_raw = s_raw
            except Exception as e:
                _log.warning(f"api_analyze: failed to load assembly spec {assembly_spec.filename}: {e}")

    clarification_items: List[str] = []
    if user_clarifications:
        try:
            parsed = json.loads(user_clarifications)
            if isinstance(parsed, list):
                clarification_items = [str(x).strip() for x in parsed if str(x).strip()]
        except Exception:
            clarification_items = []
    # DWG JSON не подмешивается в этап 2 основного отчёта — только для cad_ai_report и кэша.
    cad_context_full = (cad_context or "").strip()
    if cad_context_full and len(cad_context_full) > CAD_CONTEXT_MAX_CHARS:
        cad_context_full = cad_context_full[:CAD_CONTEXT_MAX_CHARS] + (
            "\n\n[... CAD JSON обрезан по лимиту CAD_CONTEXT_MAX_CHARS ...]"
        )

    econ_raw = (economics_params or "").strip()
    if len(econ_raw) > ECONOMICS_PARAMS_FORM_MAX_CHARS:
        econ_raw = econ_raw[:ECONOMICS_PARAMS_FORM_MAX_CHARS]
    econ_prompt = _economics_form_to_prompt(econ_raw)

    # Автоматическое извлечение точных данных штампа (масса, материал, наименование) из PDF чертежа
    if (file.filename or "").lower().endswith(".pdf"):
        try:
            from core.utils import extract_pdf_drawing_meta
            pdf_meta = extract_pdf_drawing_meta(raw)
            meta_items = []
            if pdf_meta.get("part_name"):
                meta_items.append(f"- Наименование детали: {pdf_meta['part_name']}")
            if pdf_meta.get("designation"):
                meta_items.append(f"- Обозначение (шифр чертежа): {pdf_meta['designation']}")
            if pdf_meta.get("material"):
                meta_items.append(f"- Материал по чертежу (графа 3): {pdf_meta['material']}")
            if pdf_meta.get("mass_kg"):
                meta_items.append(f"- ТОЧНАЯ МАССА ДЕТАЛИ (графа 5 штампа ГОСТ 2.104): {pdf_meta['mass_kg']} кг")
                meta_items.append(f"ВНИМАНИЕ: СТРОГО использовать фактическую массу детали {pdf_meta['mass_kg']} кг без округления! КАТЕГОРИЧЕСКИ ЗАПРЕЩЕНО ОКРУГЛЯТЬ МАССУ ДЕТАЛИ И МАССУ ЗАГОТОВКИ ПРИ РАСЧЁТАХ!")
            if meta_items:
                econ_prompt = "ТОЧНЫЕ ДАННЫЕ ИЗ ШТАМПА ЧЕРТЕЖА (ГОСТ 2.104):\n" + "\n".join(meta_items) + "\n\n" + econ_prompt
        except Exception as e:
            _log.warning(f"api_analyze: failed to extract PDF drawing meta: {e}")
    effective_tp = tech_process
    if (effective_tp or "auto").strip().lower() == "auto":
        pre_tp = detect_suggested_tech_process(
            raw if (file.filename or "").lower().endswith(".pdf") else None,
            file.filename,
            "",
        )
        if pre_tp.get("code") in ("laser", "assembly_welding"):
            effective_tp = pre_tp["code"]
    econ_prompt = _prepend_tech_process_instruction(effective_tp, econ_prompt)

    # В этапе 1 (api_analyze) формируется предпросмотр, определяются уточнения и рекомендованный техпроцесс.
    # Кэширование финального результата выполняется на этапе api_analyze_complete.
    try:
        image = await run_in_threadpool(load_image_from_bytes, file.filename, raw)
    except Exception as e:
        _log.exception("api_analyze: не удалось открыть файл чертежа")
        raise _upload_open_http_exception(e) from e

    acquired = False
    try:
        acquired = _analyze_semaphore.acquire(timeout=5)
        if not acquired:
            return JSONResponse(
                status_code=429,
                content={"ok": False, "error_code": "ANALYZE_BUSY", "error": "Сервис перегружен, повторите позже"},
            )
        from ai.pipeline import run_drawing_finalize, run_drawing_phase1

        settings = _merge_enterprise_settings_from_json(enterprise_settings, economics_params=econ_raw)
        phase1 = await run_in_threadpool(
            run_drawing_phase1,
            get_engine(),
            image,
            settings,
            tech_text,
            econ_prompt,
            parts_images,
            spec_image,
        )
        questions = [str(q).strip() for q in (phase1.get("questions") or []) if str(q).strip()]

        suggested_info = detect_suggested_tech_process(
            drawing_raw=raw,
            filename=file.filename,
            stage1_text=phase1.get("stage1_text", ""),
        )

        is_auto_mode = not tech_process or str(tech_process).strip().lower() in ("auto", "none")
        effective_process_for_sess = suggested_info["code"] if is_auto_mode else tech_process

        if is_auto_mode or questions:
            sid = secrets.token_urlsafe(24)
            _clarify_session_put(
                sid,
                {
                    "drawing_raw": raw,
                    "drawing_filename": file.filename or "drawing",
                    "tech_raw": tech_raw,
                    "enterprise_settings": enterprise_settings,
                    "tech_text": tech_text,
                    "res1": phase1["stage1_text"],
                    "questions": questions,
                    "prior_usage": phase1["prior_usage"],
                    "settings_dict": settings.to_dict(),
                    "user_clarifications": clarification_items,
                    "cad_context": cad_context_full,
                    "economics_params": econ_raw,
                    "tech_process": effective_process_for_sess,
                    "suggested_tech_process": suggested_info["code"],
                    "suggested_tech_process_name": suggested_info["name"],
                    "suggested_tech_process_reason": suggested_info["reason"],
                },
            )
            preview = await run_in_threadpool(preview_png_base64, image)
            return JSONResponse(
                {
                    "ok": True,
                    "needs_clarification": True,
                    "session_id": sid,
                    "clarification_questions": questions,
                    "suggested_tech_process": suggested_info["code"],
                    "suggested_tech_process_name": suggested_info["name"],
                    "suggested_tech_process_reason": suggested_info["reason"],
                    "batch_size_default": getattr(settings, "batch_size", None) or 1,
                    "stage1_summary": (phase1.get("stage1_text") or "")[:2500],
                    "preview_png_base64": preview,
                    "api_usage": phase1.get("api_usage"),
                    "filename": file.filename,
                    "tech_card_attached": tech_card_attached,
                    "tech_card_chars": len(tech_text) if tech_text else 0,
                    "cached": False,
                }
            )

        out = await run_in_threadpool(
            run_drawing_finalize,
            get_engine(),
            phase1["stage1_text"],
            tech_text,
            settings,
            [f"Дополнительные данные пользователя #{i + 1}" for i in range(len(clarification_items))],
            clarification_items,
            phase1["prior_usage"],
            econ_prompt,
        )
        await _attach_cad_ai_report(out, cad_context_full)
    except Exception as e:
        error_text = str(e) or "UNKNOWN_ERROR"
        if "LLM_AUTH_FAILED" in error_text:
            error_code = "LLM_AUTH_FAILED"
        elif "LLM_BAD_REQUEST" in error_text:
            error_code = "LLM_BAD_REQUEST"
        elif "LLM_UNAVAILABLE" in error_text:
            error_code = "LLM_UNAVAILABLE"
        elif "timeout" in error_text.lower():
            error_code = "LLM_TIMEOUT"
        else:
            error_code = "ANALYZE_FAILED"
        return JSONResponse(
            status_code=502,
            content={
                "ok": False,
                "error_code": error_code,
                "error": "Ошибка анализа",
                "detail": error_text[:300],
                "filename": file.filename,
            },
        )
    finally:
        if acquired:
            _analyze_semaphore.release()

    validation = [{"text": t, "tag": tag} for t, tag in out["validation_messages"]]
    preview = await run_in_threadpool(preview_png_base64, image)

    payload = {
        "ok": True,
        "needs_clarification": False,
        "filename": file.filename,
        "preview_png_base64": preview,
        "api_usage": out.get("api_usage"),
        "final_clean": out["final_clean"],
        "result_plain": out["result_text"],
        "validation": validation,
        "body_lines": out["body_lines"],
        "tech": out["tech_text"],
        "otk": out["otk_text"],
        "glossary": out["glossary_text"],
        "economics": out.get("economics_text") or "",
        "enterprise_settings": out.get("enterprise_settings") or {},
        "cached": False,
        "tech_card_attached": tech_card_attached,
        "tech_card_chars": len(tech_text) if tech_text else 0,
        "clarification_questions": out.get("clarification_questions") or [],
        "cad_ai_report": out.get("cad_ai_report") or "",
    }
    enrich_analyze_payload(
        payload,
        final_clean=out["final_clean"],
        drawing_filename=file.filename or "",
        enterprise_settings=payload.get("enterprise_settings"),
    )
    _cache_set(cache_key, payload)
    return JSONResponse(payload)


@app.post("/api/analyze/complete")
async def api_analyze_complete(body: AnalyzeCompleteBody) -> JSONResponse:
    """Завершение анализа после ответов пользователя на уточняющие вопросы (без повторного списания дневной квоты API)."""
    sess = _clarify_session_pop((body.session_id or "").strip())
    if not sess:
        raise HTTPException(
            status_code=404,
            detail="Сессия уточнений не найдена или истекла. Запустите анализ заново.",
        )

    questions: List[str] = list(sess.get("questions") or [])
    answers = [str(a) if a is not None else "" for a in (body.answers or [])]
    user_clarifications = [str(x).strip() for x in (sess.get("user_clarifications") or []) if str(x).strip()]
    if user_clarifications:
        for extra in user_clarifications:
            questions.insert(0, "Дополнительные данные пользователя")
            answers.insert(0, extra)
    if len(answers) < len(questions):
        answers.extend([""] * (len(questions) - len(answers)))
    else:
        answers = answers[: len(questions)]

    tech_process = body.tech_process or sess.get("tech_process") or "metal"
    if tech_process == "auto":
        tech_process = sess.get("suggested_tech_process") or "metal"

    # Применяем переданный пользователем размер партии
    batch_size_val = body.batch_size
    if not batch_size_val:
        try:
            ep_d = json.loads(sess.get("economics_params") or "{}")
            batch_size_val = ep_d.get("batch_size") or ep_d.get("order_batch_size")
        except Exception:
            batch_size_val = None

    if batch_size_val and int(batch_size_val) > 0:
        try:
            ep_dict = json.loads(sess.get("economics_params") or "{}")
            if isinstance(ep_dict, dict):
                ep_dict["batch_size"] = int(batch_size_val)
                ep_dict["order_batch_size"] = int(batch_size_val)
                sess["economics_params"] = json.dumps(ep_dict, ensure_ascii=False)
        except Exception:
            pass

    cache_key = _cache_key_for_payload(
        sess["drawing_raw"],
        sess.get("enterprise_settings"),
        sess.get("tech_raw"),
        answers,
        str(sess.get("cad_context") or ""),
        str(sess.get("economics_params") or ""),
        tech_process,
    )
    cached = _cache_get(cache_key)
    if cached:
        cr = dict(cached)
        cr["filename"] = sess.get("drawing_filename") or cr.get("filename")
        cr["cached"] = True
        cr["needs_clarification"] = False
        return JSONResponse(cr)

    raw = sess["drawing_raw"]
    filename = sess.get("drawing_filename") or "drawing"
    try:
        image = await run_in_threadpool(load_image_from_bytes, filename, raw)
    except Exception as e:
        _log.exception("api_analyze_complete: не удалось открыть файл чертежа из сессии")
        raise _upload_open_http_exception(e) from e

    acquired = False
    try:
        acquired = _analyze_semaphore.acquire(timeout=5)
        if not acquired:
            return JSONResponse(
                status_code=429,
                content={"ok": False, "error_code": "ANALYZE_BUSY", "error": "Сервис перегружен, повторите позже"},
            )
        from ai.pipeline import run_drawing_finalize

        settings = EnterpriseSettings.from_dict(sess.get("settings_dict"))
        if batch_size_val and int(batch_size_val) > 0:
            settings.batch_size = int(batch_size_val)
        series_size_val = body.series_size
        if not series_size_val:
            try:
                ep_d = json.loads(sess.get("economics_params") or "{}")
                series_size_val = ep_d.get("series_size")
            except Exception:
                series_size_val = None
        series_n = int(series_size_val) if (series_size_val and int(series_size_val) > 0) else 100
        settings.series_size = series_n

        base_econ_prompt = _economics_form_to_prompt(str(sess.get("economics_params") or "")).strip()
        batch_n = settings.batch_size if (settings.batch_size and settings.batch_size > 0) else 1
        batch_series_prompt = (
            f"ТРЕБУЕМЫЕ ПАРАМЕТРЫ ПАРТИИ И СЕРИЙНОСТИ ДЛЯ КАЛЬКУЛЯЦИИ:\n"
            f"- КОЛИЧЕСТВО ДЕТАЛЕЙ В ПАРТИИ (ТЕКУЩИЙ ЗАКАЗ / ЗАПУСК): {batch_n} шт.\n"
            f"- КОЛИЧЕСТВО ДЕТАЛЕЙ В СЕРИИ (БАЗОВЫЙ ПЛАНОВЫЙ ТИРАЖ): {series_n} шт.\n\n"
            f"СТРОГО ВЫПОЛНИ ДВУХУРОВНЕВЫЙ ЭКОНОМИЧЕСКИЙ РАСЧЕТ:\n"
            f"1) СЕРИЙНЫЙ РАСЧЕТ (при тираже {series_n} шт.): подготовительно-заключительное время Tpz делить на размер серии ({series_n} шт.): Tpz/{series_n}, "
            f"расходы на специнструмент делить на {series_n} шт. Рассчитать минимальную себестоимость и цену 1 детали в серии;\n"
            f"2) ПАРТИЙНЫЙ РАСЧЕТ (на текущую партию из {batch_n} шт.): Tpz делить на размер партии ({batch_n} шт.): Tpz/{batch_n}. "
            f"Рассчитать полную стоимость всей партии из {batch_n} шт. и стоимость 1 детали в данной партии.\n\n"
            f"В КОНЦЕ РАЗДЕЛА 'ЭКОНОМИЧЕСКИЙ РАСЧЕТ' ОБЯЗАТЕЛЬНО ВЫВЕДИ СТРОГО СЛЕДУЮЩИЕ ИТОГОВЫЕ СТРОКИ:\n"
            f"- 'Стоимость 1 детали в серии (при тираже {series_n} шт.): [сумма] руб. (без НДС), с НДС (22%): [сумма] руб.'\n"
            f"- 'Стоимость партии деталей из {batch_n} шт. (с учетом запуска и наладки): [сумма] руб. (без НДС), с НДС (22%): [сумма] руб.'\n"
            f"- 'Себестоимость одной детали (без НДС): [сумма] руб.'\n"
            f"- 'Цена продажи с учетом прибыли (без НДС): [сумма] руб.'\n"
            f"- 'Итоговая цена с НДС (22%): [сумма] руб.'\n\n"
            + (base_econ_prompt or "")
        )
        econ_prompt = batch_series_prompt

        drawing_raw = sess.get("drawing_raw")
        drawing_fname = (sess.get("drawing_filename") or "").lower()
        mass_kg_hint = None
        if drawing_raw and drawing_fname.endswith(".pdf"):
            try:
                from core.utils import extract_pdf_drawing_meta
                pdf_meta = extract_pdf_drawing_meta(drawing_raw)
                meta_items = []
                if pdf_meta.get("part_name"):
                    meta_items.append(f"- Наименование детали: {pdf_meta['part_name']}")
                if pdf_meta.get("designation"):
                    meta_items.append(f"- Обозначение (шифр чертежа): {pdf_meta['designation']}")
                if pdf_meta.get("material"):
                    meta_items.append(f"- Материал по чертежу (графа 3): {pdf_meta['material']}")
                if pdf_meta.get("mass_kg"):
                    try:
                        mass_kg_hint = float(str(pdf_meta["mass_kg"]).replace(",", "."))
                    except Exception:
                        mass_kg_hint = None
                    meta_items.append(f"- ТОЧНАЯ МАССА ДЕТАЛИ (графа 5 штампа ГОСТ 2.104): {pdf_meta['mass_kg']} кг")
                    meta_items.append(f"ВНИМАНИЕ: СТРОГО использовать фактическую массу детали {pdf_meta['mass_kg']} кг без округления! КАТЕГОРИЧЕСКИ ЗАПРЕЩЕНО ОКРУГЛЯТЬ МАССУ ДЕТАЛИ И МАССУ ЗАГОТОВКИ ПРИ РАСЧЁТАХ!")
                if meta_items:
                    econ_prompt = "ТОЧНЫЕ ДАННЫЕ ИЗ ШТАМПА ЧЕРТЕЖА (ГОСТ 2.104):\n" + "\n".join(meta_items) + "\n\n" + econ_prompt
            except Exception as e:
                _log.warning(f"api_analyze_complete: failed to extract PDF drawing meta: {e}")
        effective_tp = tech_process
        if (effective_tp or "auto").strip().lower() == "auto":
            pre_tp = detect_suggested_tech_process(
                drawing_raw if (drawing_raw and drawing_fname.endswith(".pdf")) else None,
                drawing_fname,
                sess.get("res1") or "",
            )
            if pre_tp.get("code") in ("laser", "assembly_welding"):
                effective_tp = pre_tp["code"]
        econ_prompt = _prepend_tech_process_instruction(effective_tp, econ_prompt)
        out = await run_in_threadpool(
            run_drawing_finalize,
            get_engine(),
            sess["res1"],
            sess.get("tech_text"),
            settings,
            questions,
            answers,
            sess.get("prior_usage") or {},
            econ_prompt,
            mass_kg_hint,
        )
        await _attach_cad_ai_report(out, str(sess.get("cad_context") or ""))
    except Exception as e:
        error_text = str(e) or "UNKNOWN_ERROR"
        if "LLM_AUTH_FAILED" in error_text:
            error_code = "LLM_AUTH_FAILED"
        elif "LLM_BAD_REQUEST" in error_text:
            error_code = "LLM_BAD_REQUEST"
        elif "LLM_UNAVAILABLE" in error_text:
            error_code = "LLM_UNAVAILABLE"
        elif "timeout" in error_text.lower():
            error_code = "LLM_TIMEOUT"
        else:
            error_code = "ANALYZE_FAILED"
        return JSONResponse(
            status_code=502,
            content={
                "ok": False,
                "error_code": error_code,
                "error": "Ошибка анализа",
                "detail": error_text[:300],
                "filename": filename,
            },
        )
    finally:
        if acquired:
            _analyze_semaphore.release()

    validation = [{"text": t, "tag": tag} for t, tag in out["validation_messages"]]
    preview = await run_in_threadpool(preview_png_base64, image)
    tech_text_sess = sess.get("tech_text") or ""
    tech_card_was_attached = bool(sess.get("tech_raw"))
    payload = {
        "ok": True,
        "needs_clarification": False,
        "filename": filename,
        "preview_png_base64": preview,
        "api_usage": out.get("api_usage"),
        "final_clean": out["final_clean"],
        "result_plain": out["result_text"],
        "validation": validation,
        "body_lines": out["body_lines"],
        "tech": out["tech_text"],
        "otk": out["otk_text"],
        "glossary": out["glossary_text"],
        "economics": out.get("economics_text") or "",
        "enterprise_settings": out.get("enterprise_settings") or {},
        "cached": False,
        "tech_card_attached": tech_card_was_attached,
        "tech_card_chars": len(tech_text_sess) if tech_text_sess else 0,
        "clarification_questions": out.get("clarification_questions") or [],
        "cad_ai_report": out.get("cad_ai_report") or "",
    }
    enrich_analyze_payload(
        payload,
        final_clean=out["final_clean"],
        drawing_filename=filename or "",
        enterprise_settings=payload.get("enterprise_settings"),
    )
    _cache_set(cache_key, payload)
    base_cache_key = _cache_key_for_payload(
        sess["drawing_raw"],
        sess.get("enterprise_settings"),
        sess.get("tech_raw"),
        [],
        str(sess.get("cad_context") or ""),
        str(sess.get("economics_params") or ""),
        tech_process,
    )
    _cache_set(base_cache_key, payload)
    return JSONResponse(payload)


@app.post("/api/export/word")
async def api_export_word(body: WordExportBody, background_tasks: BackgroundTasks):
    img = None
    if body.image_base64:
        try:
            b64 = body.image_base64.split(",")[-1].strip()
            img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
        except Exception as e:
            raise HTTPException(400, "Некорректное изображение") from e

    fd, path = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    try:
        save_to_word(body.content, img, body.title, path)
    except Exception as e:
        _safe_unlink(path)
        raise HTTPException(500, "Не удалось сформировать Word") from e

    background_tasks.add_task(_safe_unlink, path)
    return FileResponse(
        path,
        filename="export.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@app.post("/api/export/tcp")
async def api_export_tcp(body: TcpExportBody, background_tasks: BackgroundTasks):
    img = None
    if body.image_base64:
        try:
            b64 = body.image_base64.split(",")[-1].strip()
            img = Image.open(io.BytesIO(base64.b64decode(b64))).convert("RGB")
        except Exception as e:
            raise HTTPException(400, "Некорректное изображение") from e

    fd, path = tempfile.mkstemp(suffix=".docx")
    os.close(fd)
    try:
        save_to_tcp(
            body.content,
            path,
            image=img,
            recipient_name=body.recipient_name or "",
            outgoing_number=body.outgoing_number or "",
            outgoing_date=body.outgoing_date or "",
            drawing_filename=body.drawing_filename or "",
            supplier_line=body.supplier_line,
            commercial_rows=body.commercial_rows,
        )
    except Exception as e:
        _safe_unlink(path)
        raise HTTPException(500, "Не удалось сформировать ТКП") from e

    background_tasks.add_task(_safe_unlink, path)
    return FileResponse(
        path,
        filename="tkp.docx",
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    )


@app.post("/api/export/excel")
async def api_export_excel(body: ExcelExportBody, background_tasks: BackgroundTasks):
    rows: List[Dict[str, Any]] = []
    if body.rows:
        rows = body.rows
    elif body.content:
        rows = build_economic_rows_from_report(body.content)
    if not rows:
        raise HTTPException(400, "Нет данных для Excel (пустой расчёт или не передан content)")

    fd, path = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        save_to_excel(rows, path)
    except Exception as e:
        _safe_unlink(path)
        raise HTTPException(500, "Не удалось сформировать Excel") from e

    background_tasks.add_task(_safe_unlink, path)
    return FileResponse(
        path,
        filename="calculation.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.post("/api/export/norms")
async def api_export_norms(body: NormExportBody, background_tasks: BackgroundTasks):
    settings = _merge_enterprise_settings_from_dict(body.enterprise_settings)
    norm_data = extract_norming_data(body.content, settings)
    if not norm_data:
        raise HTTPException(400, "Данные по нормированию не найдены")

    fd, path = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        save_to_excel(norm_data, path)
    except Exception as e:
        _safe_unlink(path)
        raise HTTPException(500, "Не удалось сформировать Excel") from e

    background_tasks.add_task(_safe_unlink, path)
    return FileResponse(
        path,
        filename="norming.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.post("/api/planned-calculation/preview")
async def api_planned_calculation_preview(body: PlannedCalcPreviewBody) -> JSONResponse:
    """Плановая калькуляция только из введённых экономических параметров (без ИИ)."""
    try:
        from economics.planned_calculation_from_economics import planned_calc_preview_from_economics_json

        bundle = await run_in_threadpool(
            planned_calc_preview_from_economics_json, body.economics_params
        )
        return JSONResponse({"ok": True, "planned_calc": bundle})
    except ValueError as e:
        raise HTTPException(400, str(e)) from e
    except Exception as e:
        _log.exception("api_planned_calculation_preview")
        raise HTTPException(502, str(e)[:500]) from e


@app.post("/api/planned-calculation/generate")
async def api_planned_calculation_generate(
    request: Request, body: PlannedCalcGenerateBody
) -> JSONResponse:
    """Один вызов LLM: заполнение плановой калькуляции только по тексту отчёта ИИ."""
    client_ip = request.client.host if request.client else "unknown"
    if not _consume_daily_quota(client_ip):
        return JSONResponse(
            status_code=429,
            content={
                "ok": False,
                "error_code": "DAILY_LIMIT_EXCEEDED",
                "detail": f"Дневной лимит запросов исчерпан ({DAILY_REQUEST_LIMIT}). Лимит сбрасывается в 00:00.",
            },
        )
    econ_prompt = _economics_form_to_prompt((body.economics_params or "").strip())
    try:
        bundle, usage, model = await run_in_threadpool(
            get_engine().generate_planned_calculation_from_report,
            body.content,
            body.economics_snapshot,
            econ_prompt,
            body.enterprise_settings,
        )
        api_partial = {
            "usage": usage or {},
            "summary_ru": _format_api_usage_summary(usage or {}, model),
            "model": model,
        }
        return JSONResponse(
            {
                "ok": True,
                "planned_calc": bundle,
                "api_usage": api_partial,
                "economics_snapshot": body.economics_snapshot,
            }
        )
    except Exception as e:
        _log.exception("api_planned_calculation_generate")
        err = str(e) or "UNKNOWN_ERROR"
        if "LLM_AUTH_FAILED" in err:
            code = "LLM_AUTH_FAILED"
        elif "LLM_BAD_REQUEST" in err:
            code = "LLM_BAD_REQUEST"
        elif "LLM_UNAVAILABLE" in err or "PLANNED_CALC_JSON" in err:
            code = "PLANNED_CALC_FAILED"
        else:
            code = "PLANNED_CALC_FAILED"
        return JSONResponse(
            status_code=502,
            content={"ok": False, "error_code": code, "detail": err[:500]},
        )


@app.post("/api/export/planned-calculation")
async def api_export_planned_calculation(
    body: PlannedCalcExportBody, background_tasks: BackgroundTasks
):
    pc = body.planned_calc
    if not isinstance(pc, dict) or pc.get("v") != 3:
        raise HTTPException(400, "Ожидается planned_calc с полем v=3")

    fd, path = tempfile.mkstemp(suffix=".xlsx")
    os.close(fd)
    try:
        from economics.planned_calculation_xlsx import write_planned_calculation_xlsx

        await run_in_threadpool(write_planned_calculation_xlsx, path, pc)
    except ValueError as e:
        _safe_unlink(path)
        raise HTTPException(400, str(e)) from e
    except Exception as e:
        _safe_unlink(path)
        _log.exception("api_export_planned_calculation")
        raise HTTPException(500, "Не удалось сформировать Excel") from e

    background_tasks.add_task(_safe_unlink, path)
    return FileResponse(
        path,
        filename="planned_calculation.xlsx",
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )


@app.get("/api/health")
async def api_health():
    return {"ok": True}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("web_server:app", host="127.0.0.1", port=8000, reload=False)