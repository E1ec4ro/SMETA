import os
for k in ("NO_PROXY", "no_proxy", "HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy"):
    if k in os.environ:
        parts = [p.strip() for p in os.environ[k].split(",") if not p.strip().startswith(":") and "::" not in p]
        os.environ[k] = ",".join(parts)

import json
import re
import subprocess
import sys
import tempfile
import threading
import time
from datetime import date, datetime, time as dt_time, timedelta, timezone
from pathlib import Path
from typing import Annotated, Any

import httpx
from fastapi import Body, Depends, File, Form, Header, HTTPException, FastAPI, Request, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from backend.config import (
    ALLOWED_ORIGINS,
    API_BACKEND_TIMEOUT_SECONDS,
    API_BACKEND_URL,
    DAILY_DRAWING_LIMIT,
    INDEX_HTML,
    STATIC_DIR,
)
from backend.database import (
    add_usage,
    admin_create_user,
    admin_deactivate_user,
    admin_list_users,
    authenticate_user,
    count_user_total_analyses,
    get_usage_count,
    get_user_is_admin,
    init_db,
    log_user_login,
)
from backend.cad_bridge import (
    authorize_bridge,
    complete_bridge,
    create_bridge,
    get_bridge,
    parse_uploaded_report,
    status_for_user,
)
from backend.erp_service import (
    get_import_job,
    load_payload,
    merge_put,
    persist_payload,
    probe_erp_connection,
    public_view,
    resolve_test_credentials,
    start_import_job,
)
from backend.models import (
    ErpImportBody,
    ErpSettingsPut,
    ErpTestBody,
    LoginRequest,
    QuotaResponse,
    RegisterRequest,
    TokenResponse,
    UserContext,
)
from backend.security import create_token, decode_token
from backend.storage import (
    EnterpriseSettings,
    add_drawing_version,
    check_similar_nuances,
    compute_combined_hash,
    compute_drawing_file_hash,
    compute_params_hash,
    find_first_version_for_drawing,
    find_matching_drawing_analysis,
    count_user_saved_reports,
    csv_text_to_settings_block,
    get_directory_record,
    get_drawing_history_record,
    get_preset_nuance_tags,
    import_directory_records,
    init_storage_db,
    list_directory_categories,
    list_directory_records,
    list_nuance_history,
    list_user_history,
    ensure_workspace_profile_for_login,
    load_economics_workspace_bundle,
    load_enterprise_settings_dict,
    rollback_last_import,
    save_directory_record,
    save_drawing_analysis,
    save_drawing_nuances,
    save_economics_workspace_bundle,
    save_enterprise_settings_dict,
    soft_delete_directory_record,
)
from backend.services.dwg_analyzer import DWGAnalyzer


app = FastAPI(title="Мгновенная смета Demo API")

# Пути SPA: тот же index.html; маршрутизация в frontend/static/app.js (SITE_NAV).
SPA_SHELL_GET_PATHS: tuple[str, ...] = ("/auth", "/workspace")

if ALLOWED_ORIGINS:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=ALLOWED_ORIGINS,
        allow_credentials=False,
        allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
        allow_headers=["Authorization", "Content-Type"],
    )


@app.middleware("http")
async def no_cache_headers_middleware(request: Request, call_next):
    response = await call_next(request)
    path = request.url.path
    if path in ("/", "/workspace", "/auth") or path.startswith("/static/"):
        response.headers["Cache-Control"] = "no-cache, no-store, must-revalidate"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

if STATIC_DIR.is_dir():
    app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


@app.on_event("startup")
def startup() -> None:
    init_db()
    init_storage_db()


class SettingsImportBody(BaseModel):
    raw: str = ""


class DirectoryRecordBody(BaseModel):
    catalog: str
    category: str = ""
    record_key: str
    record_value: str = ""
    price: Any = None
    metadata: dict[str, Any] | None = None
    record_id: int | None = None


class NuanceBody(BaseModel):
    nuances: str = ""
    tags: list[str] = Field(default_factory=list)


class WordExportBody(BaseModel):
    title: str = Field(default="ОТЧЕТ", min_length=1)
    content: str = Field(min_length=1)
    image_base64: str | None = None


class ExcelExportBody(BaseModel):
    rows: list[dict[str, Any]] | None = None
    content: str | None = None


class NormExportBody(BaseModel):
    content: str = Field(min_length=1)
    enterprise_settings: dict[str, Any] | None = None


class PlannedCalcGenerateBody(BaseModel):
    content: str = Field(..., min_length=20, max_length=200_000)


class PlannedCalcExportBody(BaseModel):
    planned_calc: dict[str, Any]


class PlannedCalcPreviewBody(BaseModel):
    economics_params: str = Field(..., min_length=2, max_length=500_000)


class AnalyzeCompleteBody(BaseModel):
    session_id: str = Field(..., min_length=8, max_length=256)
    answers: list[str] = Field(default_factory=list)
    batch_size: int | None = Field(default=None, ge=1)
    series_size: int | None = Field(default=100, ge=1)
    tech_process: str | None = Field(default=None)


_PENDING_ANALYZE_TTL = 3600.0
_pending_lock = threading.Lock()
_pending_analyze: dict[str, tuple[float, dict[str, Any]]] = {}


def _pending_put(sid: str, data: dict[str, Any]) -> None:
    with _pending_lock:
        _pending_analyze[sid] = (time.time() + _PENDING_ANALYZE_TTL, data)


def _pending_take_for_user(sid: str, user_id: int) -> dict[str, Any] | None:
    with _pending_lock:
        item = _pending_analyze.get(sid)
        if not item:
            return None
        exp, data = item
        if exp < time.time():
            _pending_analyze.pop(sid, None)
            return None
        if int(data.get("user_id", -1)) != int(user_id):
            return None
        _pending_analyze.pop(sid, None)
    return data


class TcpExportBody(BaseModel):
    content: str = Field(min_length=1)
    image_base64: str | None = None
    recipient_name: str | None = ""
    outgoing_number: str | None = ""
    outgoing_date: str | None = ""
    drawing_filename: str | None = ""
    supplier_line: str | None = None


class AdminCreateUserBody(BaseModel):
    login: str = Field(..., min_length=2, max_length=80)
    password: str = Field(..., min_length=6, max_length=200)
    display_name: str = Field(default="", max_length=200)
    daily_quota: int | None = Field(
        default=None,
        description="None — лимит сервера; -1 — безлимит; >0 — анализов в сутки",
    )
    is_admin: bool = False


EMPTY_SECTION_RE = re.compile(
    r"(?:\n{0,2}(?:ДОПУСКИ ФОРМЫ \(ДФР\)|ИНСТРУМЕНТ ПО ОПЕРАЦИЯМ|РЕЖИМЫ РЕЗАНИЯ|НАИМЕНОВАНИЕ|ТПКО|ЗАГОТОВКА|ДИАМЕТРЫ И РАЗМЕРЫ):\s*\nН/Д\s*)+",
    re.IGNORECASE,
)
AUTOFILL_NOTE_RE = re.compile(
    r"\n*ПРИМЕЧАНИЕ:\s*АВТОДОБАВЛЕНЫ ПУСТЫЕ РАЗДЕЛЫ ДЛЯ СТАБИЛЬНОГО ПАРСИНГА\.\s*",
    re.IGNORECASE,
)
ALLOWED_CAD_EXTENSIONS = {".slddrw", ".sldprt", ".sldasm", ".drw", ".dwg", ".dxf"}


def build_dashboard(user_id: int) -> dict:
    analyses = count_user_total_analyses(user_id)
    reports_saved = count_user_saved_reports(user_id)
    documents_total = analyses * 2
    unfinished = max(0, analyses - reports_saved)
    savings_percent = min(92, max(8, int(12 + reports_saved * 2.2)))
    return {
        "analyses_total": analyses,
        "documents_total": documents_total,
        "reports_saved": reports_saved,
        "savings_percent": savings_percent,
        "unfinished_analyses": unfinished,
    }


def _quota_for_user(user_id: int, daily_limit_override: int | None = None) -> QuotaResponse:
    used = get_usage_count(user_id)
    daily_limit = daily_limit_override if daily_limit_override is not None else DAILY_DRAWING_LIMIT
    if daily_limit < 0:
        remaining = 999999
    else:
        remaining = max(0, daily_limit - used)
    tomorrow = datetime.combine(date.today() + timedelta(days=1), dt_time.min, tzinfo=timezone.utc)
    return QuotaResponse(
        daily_limit=daily_limit,
        used_today=used,
        remaining_today=remaining,
        reset_at=tomorrow.isoformat(),
    )


def _user_payload(user: dict) -> dict:
    return {
        "user_id": user["user_id"],
        "company": user["company"],
        "login": user["login"],
        "display_name": user["display_name"],
        "unlimited": int(user.get("daily_limit_override") or 0) < 0,
        "is_admin": bool(user.get("is_admin")),
    }


def _safe_unlink(path: str) -> None:
    try:
        os.unlink(path)
    except OSError:
        pass


def _record_response(record: dict) -> dict:
    payload = dict(record)
    if payload.get("api_usage_json"):
        try:
            import json

            payload["api_usage"] = json.loads(payload["api_usage_json"])
        except Exception:
            payload["api_usage"] = {}
    if payload.get("analysis_payload_json"):
        try:
            import json

            parsed = json.loads(payload["analysis_payload_json"])
            if isinstance(parsed, dict):
                for k in ("calc", "planned_calculation", "commercial_offer", "economics_snapshot", "canonical_report"):
                    if k in parsed and k not in payload:
                        payload[k] = parsed[k]
        except Exception:
            pass
    return _clean_payload_text(payload)


def _clean_report_text(value: Any) -> Any:
    if not isinstance(value, str) or "Н/Д" not in value:
        return value
    text = AUTOFILL_NOTE_RE.sub("\n", value)
    previous = None
    while previous != text:
        previous = text
        text = EMPTY_SECTION_RE.sub("\n", text)
    return re.sub(r"\n{3,}", "\n\n", text).strip()


def _clean_body_lines(lines: Any) -> Any:
    if not isinstance(lines, list):
        return lines
    cleaned_text = _clean_report_text("".join(str(row.get("text", "")) for row in lines if isinstance(row, dict)))
    return [{"text": line + "\n", "tag": ""} for line in cleaned_text.splitlines()] if cleaned_text else []


def _clean_payload_text(payload: dict) -> dict:
    for key in (
        "final_clean",
        "result_plain",
        "result_text",
        "tech",
        "tech_text",
        "otk",
        "otk_text",
        "glossary",
        "glossary_text",
        "economics",
        "economics_text",
    ):
        if key in payload:
            payload[key] = _clean_report_text(payload[key])
    if "body_lines" in payload:
        payload["body_lines"] = _clean_body_lines(payload["body_lines"])
    return payload


def _resolve_solidworks_script() -> Path:
    base = Path(__file__).resolve()
    candidates = [
        base.parents[3] / "solidworks_analyzer.py",
        base.parents[2] / "solidworks_analyzer.py",
    ]
    for path in candidates:
        if path.is_file():
            return path
    raise FileNotFoundError("Файл solidworks_analyzer.py не найден. Разместите его в корне проекта.")


def _shape_cad_analysis_payload(filename: str, analysis_data: dict[str, Any]) -> dict[str, Any]:
    """
    Совместимый ответ API для фронтенда:
    - сохраняем report_text (как раньше)
    - добавляем расширенный JSON (для нового пайплайна)
    """
    textual = str(analysis_data.get("textual_description") or "").strip()
    if not textual:
        textual = "Текстовое описание не сформировано."
    return {
        "ok": True,
        "filename": filename,
        "report_text": textual,
        "textual_description": textual,
        "analysis_data": analysis_data,
    }


def _user_owns_record(record: dict, user: UserContext) -> bool:
    return bool(record) and int(record.get("demo_user_id") or -1) == int(user.user_id)


def _get_user_history_record(record_id: int, user: UserContext) -> dict:
    record = get_drawing_history_record(record_id)
    if not record or not _user_owns_record(record, user):
        raise HTTPException(status_code=404, detail="Запись истории не найдена")
    return record


def _list_user_history(user: UserContext, filename: str | None = None) -> list[dict]:
    return list_user_history(user.user_id, filename)


def _similar_nuances_for_user(filename: str, tags: list[str], exclude_id: int | None, user: UserContext) -> list[dict]:
    user_record_ids = {row["id"] for row in _list_user_history(user)}
    return [row for row in check_similar_nuances(filename, tags, exclude_id) if row.get("id") in user_record_ids]


async def _request_api_backend(
    method: str,
    path: str,
    *,
    files: Any | None = None,
    data: dict[str, Any] | None = None,
    json: dict[str, Any] | None = None,
) -> httpx.Response:
    url = f"{API_BACKEND_URL}{path}"
    try:
        async with httpx.AsyncClient(timeout=API_BACKEND_TIMEOUT_SECONDS, trust_env=False) as client:
            response = await client.request(method, url, files=files, data=data, json=json)
    except httpx.RequestError as exc:
        raise HTTPException(
            status_code=502,
            detail=f"API backend недоступен: {API_BACKEND_URL}. Запустите api_backend_source на 8010.",
        ) from exc
    return response


def _raise_api_error(response: httpx.Response) -> None:
    if response.status_code < 400:
        return
    try:
        payload = response.json()
        detail = payload.get("detail") or payload.get("error") or payload
    except Exception:
        detail = response.text or response.reason_phrase
    raise HTTPException(status_code=response.status_code, detail=detail)


def _content_type_for_drawing(filename: str | None, reported: str | None) -> str:
    """Браузер/Windows иногда не ставит MIME для PDF; httpx тогда шлёт octet-stream — API раньше отклонял."""
    ext = Path(filename or "").suffix.lower()
    inferred = {
        ".pdf": "application/pdf",
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".tif": "image/tiff",
        ".tiff": "image/tiff",
    }
    base = (reported or "").strip()
    if ";" in base:
        base = base.split(";", 1)[0].strip()
    rl = base.lower()
    if rl in ("", "application/octet-stream", "binary/octet-stream", "application/x-download"):
        return inferred.get(ext, "application/octet-stream")
    return base or inferred.get(ext, "application/octet-stream")


def current_user(authorization: str = Header(default="")) -> UserContext:
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or not token:
        raise HTTPException(status_code=401, detail="Требуется авторизация")
    try:
        payload = decode_token(token)
        data = {k: payload[k] for k in UserContext.model_fields if k in payload}
        ctx = UserContext(**data)
        return ctx.model_copy(update={"is_admin": get_user_is_admin(ctx.user_id)})
    except Exception as exc:
        raise HTTPException(status_code=401, detail="Сессия истекла или недействительна") from exc


def require_admin(user: UserContext = Depends(current_user)) -> UserContext:
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Нужны права администратора")
    return user


@app.get("/")
def index() -> FileResponse:
    return FileResponse(INDEX_HTML)


def _spa_shell() -> FileResponse:
    return FileResponse(INDEX_HTML)


for _spa_path in SPA_SHELL_GET_PATHS:
    app.add_api_route(_spa_path, _spa_shell, methods=["GET"], include_in_schema=False)


@app.post("/api/auth/login", response_model=TokenResponse)
def login(payload: LoginRequest, request: Request) -> TokenResponse:
    user = authenticate_user(payload.login, payload.password)
    if user is None:
        raise HTTPException(status_code=401, detail="Неверный логин или пароль")

    client = request.client
    log_user_login(int(user["user_id"]), client.host if client else None)

    token = create_token(user)
    uid = int(user["user_id"])
    ensure_workspace_profile_for_login(uid, user["login"])
    return TokenResponse(
        access_token=token,
        user=_user_payload(user),
        quota=_quota_for_user(uid, user.get("daily_limit_override")).dict(),
        dashboard=build_dashboard(uid),
    )


@app.post("/api/auth/register", response_model=TokenResponse)
def register(payload: RegisterRequest, request: Request) -> TokenResponse:
    login_clean = payload.login.strip()
    display = (payload.display_name or "").strip() or login_clean
    try:
        admin_create_user(
            login_clean,
            payload.password,
            display,
            None,
            make_admin=False,
        )
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    user = authenticate_user(login_clean, payload.password)
    if user is None:
        raise HTTPException(status_code=500, detail="Регистрация выполнена, но вход не удался — обратитесь к администратору")

    client = request.client
    log_user_login(int(user["user_id"]), client.host if client else None)
    token = create_token(user)
    uid = int(user["user_id"])
    ensure_workspace_profile_for_login(uid, user["login"])
    return TokenResponse(
        access_token=token,
        user=_user_payload(user),
        quota=_quota_for_user(uid, user.get("daily_limit_override")).dict(),
        dashboard=build_dashboard(uid),
    )


@app.post("/api/auth/logout")
def logout() -> dict:
    return {"ok": True}


@app.get("/api/me")
def me(user: UserContext = Depends(current_user)) -> dict:
    uid = user.user_id
    return {
        "user": _user_payload(user.dict()),
        "quota": _quota_for_user(uid, user.daily_limit_override),
        "dashboard": build_dashboard(uid),
    }


@app.get("/api/quota", response_model=QuotaResponse)
def quota(user: UserContext = Depends(current_user)) -> QuotaResponse:
    return _quota_for_user(user.user_id, user.daily_limit_override)


@app.get("/api/admin/users")
def api_admin_list_users(_admin: UserContext = Depends(require_admin)) -> dict:
    return {"items": admin_list_users(), "default_daily_limit": DAILY_DRAWING_LIMIT}


@app.post("/api/admin/users")
def api_admin_create_user(body: AdminCreateUserBody, _admin: UserContext = Depends(require_admin)) -> dict:
    if body.daily_quota is not None and body.daily_quota == 0:
        raise HTTPException(
            status_code=400,
            detail="daily_quota: укажите число > 0, -1 (безлимит) или не передавайте поле (лимит сервера по умолчанию)",
        )
    if body.daily_quota is not None and body.daily_quota < -1:
        raise HTTPException(status_code=400, detail="daily_quota: некорректное значение")
    try:
        row = admin_create_user(
            body.login,
            body.password,
            body.display_name or body.login,
            body.daily_quota,
            make_admin=body.is_admin,
        )
        return {"ok": True, "user": row}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.delete("/api/admin/users/{user_id}")
def api_admin_delete_user(user_id: int, admin: UserContext = Depends(require_admin)) -> dict:
    try:
        admin_deactivate_user(user_id, admin.user_id)
        return {"ok": True}
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e


@app.get("/api/settings/enterprise")
def get_enterprise_settings(user: UserContext = Depends(current_user)) -> dict:
    settings = EnterpriseSettings.from_dict(load_enterprise_settings_dict(user_id=user.user_id))
    return {"settings": settings.to_dict()}


@app.put("/api/settings/enterprise")
def put_enterprise_settings(
    payload: dict[str, Any] = Body(default_factory=dict),
    user: UserContext = Depends(current_user),
) -> dict:
    settings = EnterpriseSettings.from_dict(payload)
    save_enterprise_settings_dict(settings.to_storage_dict(), user_id=user.user_id)
    return {"ok": True, "settings": settings.to_dict()}


@app.get("/api/settings/economics-workspace")
def get_economics_workspace(user: UserContext = Depends(current_user)) -> dict:
    bundle = load_economics_workspace_bundle(user.user_id)
    return {"bundle": bundle}


@app.put("/api/settings/economics-workspace")
def put_economics_workspace(
    payload: dict[str, Any] = Body(default_factory=dict),
    user: UserContext = Depends(current_user),
) -> dict:
    bundle = payload.get("bundle") if isinstance(payload.get("bundle"), dict) else payload
    save_economics_workspace_bundle(user.user_id, bundle or {})
    return {"ok": True, "bundle": bundle or {}}


@app.post("/api/settings/import-csv")
def import_settings_csv(payload: SettingsImportBody, user: UserContext = Depends(current_user)) -> dict:
    return {"text": csv_text_to_settings_block(payload.raw)}


@app.post("/api/preview")
async def preview(file: UploadFile = File(...), user: UserContext = Depends(current_user)) -> dict:
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Файл пустой")
    response = await _request_api_backend(
        "POST",
        "/api/preview",
        files={
            "file": (
                file.filename or "drawing",
                raw,
                _content_type_for_drawing(file.filename, file.content_type),
            )
        },
    )
    _raise_api_error(response)
    return response.json()


@app.post("/api/analyze")
async def analyze(
    file: UploadFile = File(...),
    tech_card: Annotated[UploadFile | None, File()] = None,
    enterprise_settings: str | None = Form(None),
    user_clarifications: str | None = Form(None),
    cad_context: str | None = Form(None),
    economics_params: str | None = Form(None),
    erp_context: str | None = Form(None),
    tech_process: str | None = Form(None),
    from_ui: str | None = Form(None),
    assembly_parts: list[UploadFile] = File(default=[]),
    assembly_spec: Annotated[UploadFile | None, File()] = None,
    user: UserContext = Depends(current_user),
) -> dict:
    current_quota = _quota_for_user(user.user_id, user.daily_limit_override)
    if current_quota.remaining_today <= 0:
        raise HTTPException(status_code=429, detail="Дневной лимит чертежей исчерпан")

    filename = Path(file.filename or "drawing").name
    raw = await file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="Файл пустой")

    files_payload = [
        ("file", (filename, raw, _content_type_for_drawing(file.filename, file.content_type)))
    ]
    if tech_card is not None:
        tc_raw = await tech_card.read()
        if tc_raw and (tech_card.filename or "").strip():
            tc_name = Path(tech_card.filename).name
            files_payload.append(
                ("tech_card", (tc_name, tc_raw, tech_card.content_type or "application/octet-stream"))
            )

    if assembly_parts:
        for ap in assembly_parts:
            ap_raw = await ap.read()
            if ap_raw and (ap.filename or "").strip():
                ap_name = Path(ap.filename).name
                files_payload.append(
                    ("assembly_parts", (ap_name, ap_raw, ap.content_type or "application/octet-stream"))
                )

    if assembly_spec is not None:
        spec_raw = await assembly_spec.read()
        if spec_raw and (assembly_spec.filename or "").strip():
            spec_name = Path(assembly_spec.filename).name
            files_payload.append(
                ("assembly_spec", (spec_name, spec_raw, assembly_spec.content_type or "application/octet-stream"))
            )

    _ = erp_context  # опциональный контекст интеграции (демо); не пересылаем во внешний API

    # Разрешаем параметры предприятия и экономики (если не переданы из формы, берем сохраненный профиль пользователя)
    effective_enterprise = enterprise_settings
    if not effective_enterprise:
        try:
            effective_enterprise = json.dumps(load_enterprise_settings_dict(user_id=user.user_id), ensure_ascii=False)
        except Exception:
            effective_enterprise = None

    effective_economics = economics_params
    if not effective_economics:
        try:
            bundle = load_economics_workspace_bundle(user.user_id)
            if bundle:
                effective_economics = json.dumps(bundle, ensure_ascii=False)
        except Exception:
            effective_economics = None

    # Вычисляем цифровые отпечатки (хэши) чертежа и всех сопутствующих параметров
    file_hash = compute_drawing_file_hash(raw)
    tc_bytes = tc_raw if tech_card is not None else None
    params_hash = compute_params_hash(
        enterprise_settings=effective_enterprise,
        economics_params=effective_economics,
        tech_process=tech_process,
        user_clarifications=user_clarifications,
        cad_context=cad_context,
        tech_card_raw=tc_bytes,
    )
    combined_hash = compute_combined_hash(file_hash, params_hash)

    # Проверяем кэш для прямых вызовов API без сессии уточнений (например, в автотестах)
    from_ui_flag = str(from_ui or "").strip().lower() in ("true", "1", "yes")
    if not from_ui_flag:
        existing_record = find_matching_drawing_analysis(user.user_id, file_hash, params_hash)
        if existing_record:
            saved_payload = {}
            if existing_record.get("analysis_payload_json"):
                try:
                    saved_payload = json.loads(existing_record["analysis_payload_json"])
                except Exception:
                    saved_payload = {}
            if not saved_payload:
                saved_payload = {
                    "final_clean": existing_record.get("final_clean", ""),
                    "result_plain": existing_record.get("result_text", ""),
                    "tech": existing_record.get("tech_text", ""),
                    "otk": existing_record.get("otk_text", ""),
                    "glossary": existing_record.get("glossary_text", ""),
                    "economics": existing_record.get("economics_text", ""),
                }
            payload = {
                "ok": True,
                "needs_clarification": False,
                "cached": True,
                "from_database": True,
                "record": _record_response(existing_record),
                "filename": filename,
                "version_number": existing_record.get("version_number", 1),
                "first_version_id": existing_record.get("first_version_id") or existing_record["id"],
                "is_first_version": bool(existing_record.get("is_first_version")),
                "quota": current_quota,
            }
            payload.update(saved_payload)
            payload["cached"] = True
            payload["from_database"] = True
            payload["record"] = _record_response(existing_record)
            payload["quota"] = current_quota
            return payload

    # Проверяем, известен ли чертёж ранее (есть ли первая версия в БД)
    first_v = find_first_version_for_drawing(user.user_id, file_hash)
    is_parameter_change = (first_v is not None)
    first_v_id = (first_v.get("first_version_id") or first_v["id"]) if first_v else None
    is_first_v = (first_v is None)

    response = await _request_api_backend(
        "POST",
        "/api/analyze",
        files=files_payload,
        data={
            k: v
            for k, v in {
                "enterprise_settings": effective_enterprise,
                "user_clarifications": user_clarifications,
                "cad_context": cad_context,
                "economics_params": effective_economics,
                "tech_process": tech_process,
            }.items()
            if v is not None
        }
        or None,
    )
    _raise_api_error(response)
    out = _clean_payload_text(response.json())
    if not out.get("ok"):
        raise HTTPException(status_code=502, detail=out.get("error") or "API backend вернул ошибку анализа")

    updated_quota = _quota_for_user(user.user_id, user.daily_limit_override)

    if out.get("needs_clarification") and out.get("session_id"):
        sid = str(out["session_id"])
        _pending_put(
            sid,
            {
                "user_id": user.user_id,
                "login": user.login,
                "display_name": user.display_name or user.login,
                "raw": raw,
                "filename": filename,
                "file_hash": file_hash,
                "params_hash": params_hash,
                "combined_hash": combined_hash,
                "first_version_id": first_v_id,
                "is_first_version": 1 if is_first_v else 0,
                "is_parameter_change": is_parameter_change,
                "enterprise_settings": enterprise_settings,
                "economics_params": economics_params,
                "tech_process": tech_process,
                "user_clarifications": user_clarifications,
                "cad_context": cad_context,
            },
        )
        add_usage(user.user_id, filename)
        updated_quota = _quota_for_user(user.user_id, user.daily_limit_override)
        return {
            "ok": True,
            "needs_clarification": True,
            "session_id": sid,
            "clarification_questions": out.get("clarification_questions") or [],
            "suggested_tech_process": out.get("suggested_tech_process"),
            "suggested_tech_process_name": out.get("suggested_tech_process_name"),
            "suggested_tech_process_reason": out.get("suggested_tech_process_reason"),
            "batch_size_default": out.get("batch_size_default") or 1,
            "stage1_summary": out.get("stage1_summary") or "",
            "preview_png_base64": out.get("preview_png_base64"),
            "api_usage": out.get("api_usage"),
            "filename": filename,
            "tech_card_attached": out.get("tech_card_attached"),
            "tech_card_chars": out.get("tech_card_chars"),
            "quota": updated_quota,
        }

    comment_msg = "Demo web upload"
    if is_parameter_change and first_v_id:
        comment_msg += f" (перерасчёт: изменены параметры, опирается на первую версию #{first_v_id})"

    with tempfile.TemporaryDirectory() as temp_dir:
        source_path = Path(temp_dir) / filename
        source_path.write_bytes(raw)
        record = add_drawing_version(
            str(source_path),
            user_id=user.user_id,
            login=user.login,
            user_name=user.display_name or user.login,
            comment=comment_msg,
            file_hash=file_hash,
            params_hash=params_hash,
            combined_hash=combined_hash,
            first_version_id=first_v_id,
            is_first_version=1 if is_first_v else 0,
        )

    saved_record = save_drawing_analysis(
        record["id"],
        out,
        file_hash=file_hash,
        params_hash=params_hash,
        combined_hash=combined_hash,
        first_version_id=first_v_id or record["id"],
        is_first_version=1 if is_first_v else 0,
    )
    add_usage(user.user_id, filename)
    updated_quota = _quota_for_user(user.user_id, user.daily_limit_override)

    payload = {
        "ok": True,
        "needs_clarification": False,
        "record": _record_response(saved_record),
        "filename": filename,
        "version_number": saved_record.get("version_number", 1),
        "first_version_id": saved_record.get("first_version_id") or saved_record["id"],
        "is_first_version": bool(saved_record.get("is_first_version")),
        "quota": updated_quota,
    }
    payload.update(out)
    payload["cached"] = bool(out.get("cached", False))
    payload["record"] = _record_response(saved_record)
    payload["quota"] = updated_quota
    return payload


@app.post("/api/analyze-cad")
async def analyze_cad(
    cad_file: UploadFile = File(...),
    user: UserContext = Depends(current_user),
) -> dict:
    filename = Path(cad_file.filename or "drawing").name
    ext = Path(filename.lower()).suffix
    if ext not in ALLOWED_CAD_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail="Недопустимый тип CAD-файла. Разрешены: SLDPRT, SLDASM, SLDDRW, DRW, DWG, DXF.",
        )
    raw = await cad_file.read()
    if not raw:
        raise HTTPException(status_code=400, detail="CAD-файл пустой")

    def _fallback_payload_from_remote(payload: dict[str, Any]) -> dict[str, Any]:
        textual = str(payload.get("textual_description") or payload.get("report_text") or "").strip()
        if textual:
            payload["textual_description"] = textual
            payload["report_text"] = textual
        return payload

    with tempfile.TemporaryDirectory() as temp_dir:
        input_path = Path(temp_dir) / filename
        input_path.write_bytes(raw)
        analyzer = DWGAnalyzer()
        try:
            analysis_data = analyzer.analyze(input_path)
        except subprocess.TimeoutExpired as exc:
            raise HTTPException(status_code=504, detail="DWG-анализ превысил лимит времени.") from exc
        except Exception as local_exc:
            # Фолбэк: если локальный DWG-анализ не сработал, пробуем внешний API backend.
            try:
                response = await _request_api_backend(
                    "POST",
                    "/api/analyze-cad",
                    files={
                        "cad_file": (
                            filename,
                            raw,
                            cad_file.content_type or "application/octet-stream",
                        )
                    },
                )
                _raise_api_error(response)
                remote_payload = response.json()
                if isinstance(remote_payload, dict) and remote_payload.get("ok"):
                    return _fallback_payload_from_remote(remote_payload)
            except Exception:
                pass

            msg = str(local_exc).strip() or "Ошибка чтения DWG/DXF."
            if "ODA File Converter" in msg and ext == ".dwg":
                msg = (
                    "Локальный DWG-анализ недоступен: не найден ODA File Converter. "
                    "Установите ODA CLI или задайте DEMO_DWG2DXF_CMD_TEMPLATE. "
                    "Временный обход: загрузите DXF."
                )
            raise HTTPException(status_code=502, detail=msg[:500]) from local_exc

    return _shape_cad_analysis_payload(filename, analysis_data)


@app.post("/api/analyze/complete")
async def analyze_complete(
    body: AnalyzeCompleteBody,
    user: UserContext = Depends(current_user),
) -> dict:
    current_quota = _quota_for_user(user.user_id, user.daily_limit_override)
    if current_quota.remaining_today <= 0:
        raise HTTPException(status_code=429, detail="Дневной лимит чертежей исчерпан")

    pending = _pending_take_for_user(body.session_id.strip(), user.user_id)
    if not pending:
        raise HTTPException(status_code=404, detail="Сессия уточнений не найдена или истекла. Запустите анализ заново.")

    complete_payload = {
        "session_id": body.session_id.strip(),
        "answers": list(body.answers or []),
    }
    if body.batch_size:
        complete_payload["batch_size"] = int(body.batch_size)
    if body.series_size:
        complete_payload["series_size"] = int(body.series_size)
    if body.tech_process:
        complete_payload["tech_process"] = str(body.tech_process).strip()

    raw = pending["raw"]
    filename = pending["filename"]
    file_hash = pending.get("file_hash") or compute_drawing_file_hash(raw)

    # Учитываем выбранные пользователем в модалке уточнений техпроцесс и размер партии
    final_tech_proc = body.tech_process or pending.get("tech_process") or "metal"
    final_econ_params = pending.get("economics_params")
    if (body.batch_size and int(body.batch_size) > 0) or (body.series_size and int(body.series_size) > 0):
        try:
            ep_d = json.loads(final_econ_params or "{}")
            if isinstance(ep_d, dict):
                if body.batch_size and int(body.batch_size) > 0:
                    ep_d["batch_size"] = int(body.batch_size)
                    ep_d["order_batch_size"] = int(body.batch_size)
                if body.series_size and int(body.series_size) > 0:
                    ep_d["series_size"] = int(body.series_size)
                final_econ_params = json.dumps(ep_d, ensure_ascii=False)
        except Exception:
            pass

    params_hash = compute_params_hash(
        enterprise_settings=pending.get("enterprise_settings"),
        economics_params=final_econ_params,
        tech_process=final_tech_proc,
        user_clarifications=pending.get("user_clarifications"),
        cad_context=pending.get("cad_context"),
    )
    combined_hash = compute_combined_hash(file_hash, params_hash)

    # Проверяем, есть ли уже сохраненный анализ для этого чертежа и параметров
    existing_record = find_matching_drawing_analysis(user.user_id, file_hash, params_hash)
    if existing_record and existing_record.get("analysis_payload_json"):
        try:
            saved_out = json.loads(existing_record["analysis_payload_json"])
            if isinstance(saved_out, dict) and saved_out.get("ok"):
                saved_out["cached"] = True
                saved_out["from_database"] = True
                updated_quota = _quota_for_user(user.user_id, user.daily_limit_override)
                payload = {
                    "ok": True,
                    "needs_clarification": False,
                    "record": _record_response(existing_record),
                    "filename": filename,
                    "version_number": existing_record.get("version_number", 1),
                    "first_version_id": existing_record.get("first_version_id") or existing_record["id"],
                    "is_first_version": bool(existing_record.get("is_first_version")),
                    "quota": updated_quota,
                }
                payload.update(saved_out)
                payload["cached"] = True
                payload["from_database"] = True
                payload["record"] = _record_response(existing_record)
                payload["quota"] = updated_quota
                return payload
        except Exception:
            pass

    response = await _request_api_backend(
        "POST",
        "/api/analyze/complete",
        json=complete_payload,
    )
    _raise_api_error(response)
    out = _clean_payload_text(response.json())
    if not out.get("ok"):
        raise HTTPException(status_code=502, detail=out.get("error") or "Ошибка завершения анализа")
    first_v_id = pending.get("first_version_id")
    is_first_v = pending.get("is_first_version", 0)
    is_param_change = pending.get("is_parameter_change", False)

    comment_msg = "Demo web upload (после уточнений)"
    if is_param_change and first_v_id:
        comment_msg += f" (перерасчёт: изменены параметры, опирается на первую версию #{first_v_id})"

    with tempfile.TemporaryDirectory() as temp_dir:
        source_path = Path(temp_dir) / filename
        source_path.write_bytes(raw)
        record = add_drawing_version(
            str(source_path),
            user_id=user.user_id,
            login=user.login,
            user_name=user.display_name or user.login,
            comment=comment_msg,
            file_hash=file_hash,
            params_hash=params_hash,
            combined_hash=combined_hash,
            first_version_id=first_v_id,
            is_first_version=is_first_v,
        )

    saved_record = save_drawing_analysis(
        record["id"],
        out,
        file_hash=file_hash,
        params_hash=params_hash,
        combined_hash=combined_hash,
        first_version_id=first_v_id or record["id"],
        is_first_version=is_first_v,
    )
    updated_quota = _quota_for_user(user.user_id, user.daily_limit_override)

    payload = {
        "ok": True,
        "needs_clarification": False,
        "record": _record_response(saved_record),
        "filename": filename,
        "version_number": saved_record.get("version_number", 1),
        "first_version_id": saved_record.get("first_version_id") or saved_record["id"],
        "is_first_version": bool(saved_record.get("is_first_version")),
        "quota": updated_quota,
    }
    payload.update(out)
    payload["cached"] = bool(out.get("cached", False))
    payload["record"] = _record_response(saved_record)
    payload["quota"] = updated_quota
    return payload


@app.get("/api/history")
def history(filename: str | None = None, user: UserContext = Depends(current_user)) -> dict:
    return {"items": [_record_response(row) for row in _list_user_history(user, filename)]}


@app.get("/api/history/{record_id}")
def history_record(record_id: int, user: UserContext = Depends(current_user)) -> dict:
    record = _get_user_history_record(record_id, user)
    return {"record": _record_response(record)}


@app.get("/api/history/{record_id}/preview")
async def history_preview(record_id: int, user: UserContext = Depends(current_user)) -> dict:
    record = _get_user_history_record(record_id, user)
    path = Path(record["file_path"])
    if not path.is_file():
        alt_path = Path("D:" + str(path)[2:]) if str(path).startswith("C:") else Path("C:" + str(path)[2:])
        if alt_path.is_file():
            path = alt_path
        else:
            raise HTTPException(status_code=404, detail="Файл версии не найден")
    raw = path.read_bytes()
    response = await _request_api_backend(
        "POST",
        "/api/preview",
        files={"file": (record["filename"], raw, _content_type_for_drawing(record.get("filename"), None))},
    )
    _raise_api_error(response)
    payload = response.json()
    payload["record"] = _record_response(record)
    return payload


@app.get("/api/history/{record_id}/file")
def history_file(record_id: int, user: UserContext = Depends(current_user)) -> FileResponse:
    record = _get_user_history_record(record_id, user)
    if not record:
        raise HTTPException(status_code=404, detail="Файл версии не найден")
    path = Path(record["file_path"])
    if not path.is_file():
        alt_path = Path("D:" + str(path)[2:]) if str(path).startswith("C:") else Path("C:" + str(path)[2:])
        if alt_path.is_file():
            path = alt_path
        else:
            raise HTTPException(status_code=404, detail="Файл версии не найден")
    return FileResponse(str(path), filename=record["filename"])


@app.get("/api/nuances/presets")
def nuance_presets(user: UserContext = Depends(current_user)) -> dict:
    return {"items": get_preset_nuance_tags()}


@app.get("/api/nuances/similar")
def nuance_similar(
    filename: str = "",
    tags: str = "",
    exclude_id: int | None = None,
    user: UserContext = Depends(current_user),
) -> dict:
    tag_list = [tag.strip() for tag in tags.split(",") if tag.strip()]
    return {"items": _similar_nuances_for_user(filename, tag_list, exclude_id, user)}


@app.get("/api/history/{record_id}/nuances")
def nuance_history(record_id: int, user: UserContext = Depends(current_user)) -> dict:
    _get_user_history_record(record_id, user)
    return {"items": list_nuance_history(record_id)}


@app.put("/api/history/{record_id}/nuances")
def save_nuances(record_id: int, body: NuanceBody, user: UserContext = Depends(current_user)) -> dict:
    _get_user_history_record(record_id, user)
    record = save_drawing_nuances(record_id, body.nuances, body.tags, user.display_name or user.login)
    return {"record": _record_response(record), "history": list_nuance_history(record_id)}


@app.get("/api/directories/catalogs")
def directory_catalogs(user: UserContext = Depends(current_user)) -> dict:
    return {"items": ["Материалы", "Оборудование", "Инструмент", "ГОСТы"]}


@app.get("/api/directories/{catalog}/categories")
def directory_categories(catalog: str, user: UserContext = Depends(current_user)) -> dict:
    return {"items": list_directory_categories(catalog)}


@app.get("/api/directories/{catalog}")
def directory_records(
    catalog: str,
    search: str = "",
    category: str = "",
    include_deleted: bool = False,
    user: UserContext = Depends(current_user),
) -> dict:
    return {"items": list_directory_records(catalog, search, category, include_deleted)}


@app.get("/api/directories/record/{record_id}")
def directory_record(record_id: int, user: UserContext = Depends(current_user)) -> dict:
    record = get_directory_record(record_id)
    if not record:
        raise HTTPException(status_code=404, detail="Запись справочника не найдена")
    return {"record": record}


@app.post("/api/directories/record")
def directory_record_save(body: DirectoryRecordBody, user: UserContext = Depends(current_user)) -> dict:
    record = save_directory_record(
        catalog=body.catalog,
        category=body.category,
        record_key=body.record_key,
        record_value=body.record_value,
        price=body.price,
        metadata=body.metadata,
        user_name=user.display_name or user.login,
        role="ADMIN",
        record_id=body.record_id,
    )
    return {"record": record}


@app.delete("/api/directories/record/{record_id}")
def directory_record_delete(record_id: int, user: UserContext = Depends(current_user)) -> dict:
    soft_delete_directory_record(record_id, user.display_name or user.login, "ADMIN")
    return {"ok": True}


@app.post("/api/directories/{catalog}/import")
async def directory_import(catalog: str, file: UploadFile = File(...), user: UserContext = Depends(current_user)) -> dict:
    suffix = Path(file.filename or "").suffix or ".csv"
    fd, path = tempfile.mkstemp(suffix=suffix)
    os.close(fd)
    try:
        Path(path).write_bytes(await file.read())
        return import_directory_records(path, catalog, user.display_name or user.login, "ADMIN")
    finally:
        _safe_unlink(path)


@app.post("/api/directories/rollback-last-import")
def directory_rollback(user: UserContext = Depends(current_user)) -> dict:
    return rollback_last_import(user.display_name or user.login, "ADMIN")


@app.post("/api/export/word")
async def export_word(body: WordExportBody, user: UserContext = Depends(current_user)):
    response = await _request_api_backend("POST", "/api/export/word", json=body.dict())
    _raise_api_error(response)
    return Response(
        content=response.content,
        media_type=response.headers.get(
            "content-type",
            "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        ),
        headers={"Content-Disposition": response.headers.get("content-disposition", 'attachment; filename="export.docx"')},
    )


@app.post("/api/export/excel")
async def export_excel(body: ExcelExportBody, user: UserContext = Depends(current_user)):
    response = await _request_api_backend("POST", "/api/export/excel", json=body.dict())
    _raise_api_error(response)
    return Response(
        content=response.content,
        media_type=response.headers.get(
            "content-type",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ),
        headers={"Content-Disposition": response.headers.get("content-disposition", 'attachment; filename="calculation.xlsx"')},
    )


@app.post("/api/export/tcp")
async def export_tcp(body: TcpExportBody, user: UserContext = Depends(current_user)):
    response = await _request_api_backend("POST", "/api/export/tcp", json=body.dict())
    _raise_api_error(response)
    return Response(
        content=response.content,
        media_type=response.headers.get("content-type", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"),
        headers={"Content-Disposition": response.headers.get("content-disposition", 'attachment; filename="tkp.docx"')},
    )


@app.post("/api/export/norms")
async def export_norms(body: NormExportBody, user: UserContext = Depends(current_user)):
    response = await _request_api_backend("POST", "/api/export/norms", json=body.dict())
    _raise_api_error(response)
    return Response(
        content=response.content,
        media_type=response.headers.get(
            "content-type",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ),
        headers={"Content-Disposition": response.headers.get("content-disposition", 'attachment; filename="norming.xlsx"')},
    )


@app.post("/api/planned-calculation/preview")
async def planned_calculation_preview(
    body: PlannedCalcPreviewBody, user: UserContext = Depends(current_user)
) -> dict[str, Any]:
    response = await _request_api_backend(
        "POST", "/api/planned-calculation/preview", json=body.dict()
    )
    _raise_api_error(response)
    return response.json()


@app.post("/api/planned-calculation/generate")
async def planned_calculation_generate(
    body: PlannedCalcGenerateBody, user: UserContext = Depends(current_user)
) -> dict[str, Any]:
    response = await _request_api_backend("POST", "/api/planned-calculation/generate", json=body.dict())
    _raise_api_error(response)
    return response.json()


@app.post("/api/export/planned-calculation")
async def export_planned_calculation(
    body: PlannedCalcExportBody, user: UserContext = Depends(current_user)
):
    response = await _request_api_backend("POST", "/api/export/planned-calculation", json=body.dict())
    _raise_api_error(response)
    return Response(
        content=response.content,
        media_type=response.headers.get(
            "content-type",
            "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        ),
        headers={
            "Content-Disposition": response.headers.get(
                "content-disposition", 'attachment; filename="planned_calculation.xlsx"'
            )
        },
    )


@app.get("/api/integrations/erp")
def api_erp_get(user: UserContext = Depends(current_user)) -> dict[str, Any]:
    payload = load_payload(user.user_id)
    if not payload:
        return {"configured": False}
    return {"configured": True, "settings": public_view(payload)}


@app.put("/api/integrations/erp")
def api_erp_put(body: ErpSettingsPut, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    existing = load_payload(user.user_id)
    merged = merge_put(existing, body)
    persist_payload(merged, user.user_id)
    return {"ok": True, "settings": public_view(merged)}


@app.post("/api/integrations/erp/test")
async def api_erp_test(body: ErpTestBody, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    saved = load_payload(user.user_id)
    creds = resolve_test_credentials(user.user_id, body, saved)
    if creds is None or not (creds.base_url or "").strip():
        raise HTTPException(status_code=400, detail="Укажите URL API в форме или сохраните настройки.")
    ok, msg = await probe_erp_connection(creds.base_url.strip())
    if saved is not None:
        saved.last_test_ok = ok
        saved.last_test_at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        saved.last_test_message = msg
        persist_payload(saved, user.user_id)
    return {"ok": ok, "message": msg, "meta_saved": saved is not None}


@app.post("/api/integrations/erp/import")
def api_erp_import(body: ErpImportBody, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    saved = load_payload(user.user_id)
    if not saved or not (saved.base_url or "").strip():
        raise HTTPException(status_code=400, detail="Сохраните параметры подключения.")
    job_id, reused = start_import_job(user.user_id, body.idempotency_key)
    saved.last_import_job_id = job_id
    saved.last_import_status = "running"
    saved.last_import_finished_at = None
    saved.last_import_rows = None
    persist_payload(saved, user.user_id)
    return {"ok": True, "job_id": job_id, "reused": reused}


@app.get("/api/integrations/erp/import/{job_id}")
def api_erp_import_status(job_id: str, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    rec = get_import_job(job_id, user.user_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Задание не найдено")
    return {"ok": True, "job": rec}


@app.post("/api/cad-bridge/init")
def api_cad_bridge_init(request: Request, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    bridge_id, carrier = create_bridge(request, user.user_id)
    return {"bridge_id": bridge_id, "carrier": carrier}


@app.get("/api/cad-bridge/{bridge_id}/status")
def api_cad_bridge_status(bridge_id: str, user: UserContext = Depends(current_user)) -> dict[str, Any]:
    st = status_for_user(bridge_id, user.user_id)
    if st is None:
        raise HTTPException(status_code=404, detail="Сессия обмена не найдена или у вас нет доступа")
    return st


@app.post("/api/cad-bridge/{bridge_id}/submit")
async def api_cad_bridge_submit(
    bridge_id: str,
    request: Request,
    file: UploadFile | None = File(None),
    authorization: str = Header(default=""),
    x_bridge_token: str | None = Header(None, alias="X-Bridge-Token"),
) -> dict[str, Any]:
    rec = get_bridge(bridge_id)
    if not rec:
        raise HTTPException(status_code=404, detail="Сессия обмена не найдена")
    if not authorize_bridge(rec, authorization, x_bridge_token):
        raise HTTPException(status_code=403, detail="Нет доступа к отправке результата")

    report_text = ""
    fn = (file.filename if file else "") or ""
    if file is not None and fn.strip():
        raw = await file.read()
        if not raw:
            raise HTTPException(status_code=400, detail="Пустой файл")
        report_text = parse_uploaded_report(raw)
    else:
        ct = (request.headers.get("content-type") or "").lower()
        if "application/json" not in ct:
            raise HTTPException(
                status_code=400,
                detail="Ожидается JSON с полем report_text или файл результата (.json / текст)",
            )
        try:
            data = await request.json()
        except Exception as exc:
            raise HTTPException(status_code=400, detail="Некорректный JSON") from exc
        if not isinstance(data, dict):
            raise HTTPException(status_code=400, detail="Тело запроса должно быть объектом JSON")
        report_text = str(data.get("report_text", "")).strip()

    if not report_text:
        raise HTTPException(status_code=400, detail="Укажите непустой report_text")
    if len(report_text) > 2_000_000:
        raise HTTPException(status_code=400, detail="report_text слишком длинный")

    if not complete_bridge(bridge_id, report_text):
        raise HTTPException(status_code=500, detail="Не удалось сохранить результат")
    return {"ok": True, "state": "completed"}
