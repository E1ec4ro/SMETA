"""
Общая логика анализа чертежа: постобработка ответа ИИ (результат, ТП, ОТК, глоссарий).
Используется десктопом (main.py) и веб-сервером.
"""
import re
from typing import Any, Dict, List, Tuple

from ai.ai_engine import _format_api_usage_summary, _merge_usage
from core.config import TECH_CARD_MAX_CHARS
from core.database import GLOSSARY_DB, GOST_MATERIAL_DATABASE
from core.enterprise_settings import EnterpriseSettings
from core.utils import build_norming_summary, extract_economics_section

DFR_SYMBOLS = ["//", "⊥", "◎", "▱", "⌖"]

_CLARIF_MARKERS = (
    "УТОЧНЕНИЯ_ДЛЯ_ПОЛЬЗОВАТЕЛЯ:",
    "УТОЧНЕНИЯ ДЛЯ ПОЛЬЗОВАТЕЛЯ:",
)


def _steel_mark_mentioned(full_text: str, steel: str) -> bool:
    """Проверка вхождения марки стали без ложных совпадений (напр. «20» внутри «120» или «20Х13»)."""
    if not full_text or not steel:
        return False
    st = steel.strip()
    if not st:
        return False
    if st.isdigit():
        return bool(
            re.search(
                rf"(?<![0-9.,]){re.escape(st)}(?![0-9ХхXx])",
                full_text,
                re.IGNORECASE,
            )
        )
    return bool(
        re.search(
            rf"(?<![А-Яа-яA-Za-zёЁ0-9./\-]){re.escape(st)}(?![А-Яа-яA-Za-zёЁ0-9])",
            full_text,
            re.IGNORECASE,
        )
    )


def split_clarifications(final_clean: str) -> Tuple[str, List[str]]:
    """Отрезает от ответа ИИ служебный блок с вопросами пользователю (если есть)."""
    text = (final_clean or "").strip()
    if not text:
        return final_clean or "", []
    idx = -1
    used_len = 0
    for m in _CLARIF_MARKERS:
        j = text.rfind(m)
        if j > idx:
            idx = j
            used_len = len(m)
    if idx < 0:
        return text, []
    main = text[:idx].rstrip()
    tail = text[idx + used_len :].lstrip()
    if tail.startswith(":"):
        tail = tail[1:].lstrip()
    questions: List[str] = []
    skip = {"нет", "не требуется", "не нужно", "н/д", "нет.", "-", "—", "не требуются"}
    for line in tail.splitlines():
        line_st = line.strip()
        if not line_st:
            continue
        m = re.match(r"(?i)вопрос\s*:\s*(.*)", line_st)
        if not m:
            continue
        q = (m.group(1) or "").strip()
        if not q or q.lower() in skip:
            continue
        questions.append(q)
    return main, questions


def line_display_tag(line: str) -> str:
    """Тег для подсветки строки результата (как в Tk textbox)."""
    if re.search(r"IT[0-6]\b", line, re.IGNORECASE):
        return "it6"
    if any(s in line for s in DFR_SYMBOLS):
        return "dfr"
    return ""


def _match_material_price(full_text: str, es: EnterpriseSettings) -> tuple[str, float]:
    """Подбирает марку материала и закупочную цену руб/кг из прайса предприятия или базовых тарифов."""
    low = (full_text or "").lower()
    # 1. Ищем в прайсе пользователя (material_prices_text)
    if getattr(es, "material_prices_text", ""):
        for line in es.material_prices_text.splitlines():
            parts = [p.strip() for p in re.split(r"\t|;|=", line) if p.strip()]
            if len(parts) >= 2:
                mat_label = parts[0]
                try:
                    price_val = float(parts[-1].replace(",", ".").replace(" ", ""))
                except ValueError:
                    continue
                tokens = [t for t in re.split(r"[\s,/]+", mat_label.lower()) if len(t) >= 2 and t not in ("гост", "сталь", "сплав", "алюминиевый")]
                if any(tok in low for tok in tokens):
                    return mat_label, price_val
    # 2. Базовые ориентиры по марке
    defaults = [
        (["ад33", "ад31", "д16", "д16т", "в95", "амг"], "Алюминиевый сплав (АД33/Д16Т)", 720.0),
        (["12х18н10т", "aisi 304", "08х18н10"], "Сталь 12Х18Н10Т", 890.0),
        (["40х", "30хгса"], "Сталь 40Х", 340.0),
        (["сталь 45", "ст45"], "Сталь 45", 280.0),
        (["09г2с", "ст3", "сталь 3"], "Сталь 09Г2С / Ст3", 210.0),
        (["лс59", "латун"], "Латунь ЛС59-1", 850.0),
        (["браж", "бронз"], "Бронза БрАЖ9-4", 1150.0),
        (["вт1-0", "титан"], "Титан ВТ1-0", 3200.0),
    ]
    for keys, label, price in defaults:
        if any(k in low for k in keys):
            return label, price
    return "Конструкционный прокат (базовая оценка)", 450.0


def recalculate_economics_deterministically(
    final_clean: str,
    enterprise_settings: EnterpriseSettings | None = None,
    mass_kg_hint: float | None = None,
) -> str:
    """Детерминированный пересчёт экономики на бэкенде по Тшт, Тпз и массе заготовки."""
    if not final_clean or enterprise_settings is None:
        return final_clean
    es = enterprise_settings

    # Масса детали и заготовки
    m_det = None
    m1 = re.search(r"Масса\s+готовой\s+детали[^:\n]*:\s*([\d.,]+)", final_clean, re.IGNORECASE)
    if m1:
        try:
            m_det = float(m1.group(1).replace(",", "."))
        except ValueError:
            pass
    if (m_det is None or m_det <= 0) and mass_kg_hint is not None and mass_kg_hint > 0:
        m_det = float(mass_kg_hint)
    m_zag = None
    m2 = re.search(r"Масса\s+заготовки[^:\n]*:\s*(?:[^=\n]*=\s*)?([\d.,]+)", final_clean, re.IGNORECASE)
    if m2:
        try:
            m_zag = float(m2.group(1).replace(",", "."))
        except ValueError:
            pass
    if m_zag is None and m_det is not None and m_det > 0:
        m_zag = round(m_det / 0.75, 4)

    # Нормы времени из одного раздела (чтобы не дублировать операции из НОРМИРОВАНИЕ и ПОСЛЕДОВАТЕЛЬНОСТЬ)
    scope_text = final_clean
    m_seq = re.search(
        r"ПОСЛЕДОВАТЕЛЬНОСТЬ\s+ОПЕРАЦИЙ\s*:?([\s\S]*?)(?=ЭКОНОМИЧЕСКИЙ\s+РАСЧ|ИТОГО\s+ПО\s+ВРЕМЕНИ|$)",
        final_clean,
        re.IGNORECASE,
    )
    m_norm = re.search(
        r"НОРМИРОВАНИЕ\s+ВРЕМЕНИ\s*:?([\s\S]*?)(?=ПОСЛЕДОВАТЕЛЬНОСТЬ\s+ОПЕРАЦИЙ|ЭКОНОМИЧЕСКИЙ\s+РАСЧ|ИТОГО\s+ПО\s+ВРЕМЕНИ|$)",
        final_clean,
        re.IGNORECASE,
    )
    if m_seq and re.search(r"Тшт\s*=", m_seq.group(1), re.IGNORECASE):
        scope_text = m_seq.group(1)
    elif m_norm and re.search(r"Тшт\s*=", m_norm.group(1), re.IGNORECASE):
        scope_text = m_norm.group(1)

    total_tsht = 0.0
    total_tpz = 0.0
    for line in scope_text.splitlines():
        low_line = line.lower()
        if "суммарн" in low_line or "общее время" in low_line or "итого" in low_line:
            continue
        m_tsht = re.search(r"Тшт\s*=\s*([\d.,]+)\s*мин", line, re.IGNORECASE)
        if m_tsht:
            try:
                total_tsht += float(m_tsht.group(1).replace(",", "."))
            except ValueError:
                pass
        m_tpz = re.search(r"Tpz\s*=\s*([\d.,]+)\s*мин", line, re.IGNORECASE)
        if m_tpz:
            try:
                total_tpz += float(m_tpz.group(1).replace(",", "."))
            except ValueError:
                pass
    if total_tsht <= 0:
        mt = re.search(r"Суммарное\s+Тшт[^:\n]*:\s*([\d.,]+)", final_clean, re.IGNORECASE)
        if mt:
            try:
                total_tsht = float(mt.group(1).replace(",", "."))
            except ValueError:
                pass
    if total_tpz <= 0:
        mpz = re.search(r"Суммарное\s+Tpz[^:\n]*:\s*([\d.,]+)", final_clean, re.IGNORECASE)
        if mpz:
            try:
                total_tpz = float(mpz.group(1).replace(",", "."))
            except ValueError:
                pass

    if m_zag is None or total_tsht <= 0:
        return final_clean

    mat_label, mat_price = _match_material_price(final_clean, es)
    labor_rate = float(es.effective_labor_cost_per_hour())
    overhead_pct = float(es.overhead_percent if es.overhead_percent is not None else 120.0)
    batch_n = int(es.batch_size) if (es.batch_size and int(es.batch_size) > 0) else 50
    series_n = int(es.series_size) if (es.series_size and int(es.series_size) > 0) else 100
    profit_pct = 20.0
    vat_pct = 22.0

    scale_factor = min(1.0, max(0.15, total_tsht / 30.0))
    base_tool = float(es.tool_cost_per_part or 185.0)
    base_cons = float(es.consumables_cost_per_part or 95.0)
    tool_cost = round(base_tool * scale_factor, 2)
    cons_cost = round(base_cons * scale_factor, 2)

    mat_cost = round(m_zag * mat_price, 2)
    fot_cost = round((total_tsht / 60.0) * labor_rate, 2)
    overhead_cost = round(fot_cost * (overhead_pct / 100.0), 2)
    tpz_series = round(((total_tpz / 60.0) * labor_rate) / series_n, 2)
    tpz_batch = round(((total_tpz / 60.0) * labor_rate) / batch_n, 2)

    cost_series = round(mat_cost + fot_cost + tool_cost + cons_cost + overhead_cost + tpz_series, 2)
    cost_batch = round(mat_cost + fot_cost + tool_cost + cons_cost + overhead_cost + tpz_batch, 2)
    sale_series_no_vat = round(cost_series * (1.0 + profit_pct / 100.0), 2)
    sale_series_vat = round(sale_series_no_vat * (1.0 + vat_pct / 100.0), 2)
    sale_batch_no_vat = round(cost_batch * (1.0 + profit_pct / 100.0), 2)
    sale_batch_vat = round(sale_batch_no_vat * (1.0 + vat_pct / 100.0), 2)
    total_batch_no_vat = round(sale_batch_no_vat * batch_n, 2)
    total_batch_vat = round(total_batch_no_vat * (1.0 + vat_pct / 100.0), 2)

    eco_block = (
        "ЭКОНОМИЧЕСКИЙ РАСЧЕТ:\n"
        f"1. Стоимость материала ({mat_label}): {m_zag:.4f} кг * {mat_price:.2f} руб/кг = {mat_cost:.2f} руб.\n"
        f"2. Затраты на оплату труда (ФОТ): ({total_tsht:.2f} мин / 60) * {labor_rate:.2f} руб/час = {fot_cost:.2f} руб.\n"
        f"3. Инструмент и расходники (масштабировано к Тшт): {tool_cost:.2f} + {cons_cost:.2f} = {tool_cost + cons_cost:.2f} руб.\n"
        f"4. Накладные расходы ({overhead_pct:.0f}% от ФОТ): {fot_cost:.2f} * {overhead_pct / 100.0:.2f} = {overhead_cost:.2f} руб.\n"
        f"5. Наладка (Tpz={total_tpz:.2f} мин) на 1 деталь: в серии {series_n} шт. = {tpz_series:.2f} руб., в партии {batch_n} шт. = {tpz_batch:.2f} руб.\n\n"
        f"Стоимость 1 детали в серии (при тираже {series_n} шт.): {sale_series_no_vat:.2f} руб. (без НДС), с НДС (22%): {sale_series_vat:.2f} руб.\n"
        f"Стоимость партии деталей из {batch_n} шт. (с учетом запуска и наладки): {total_batch_no_vat:.2f} руб. (без НДС), с НДС (22%): {total_batch_vat:.2f} руб.\n"
        f"Себестоимость одной детали (без НДС): {cost_batch:.2f} руб.\n"
        f"Цена продажи с учетом прибыли (без НДС): {sale_batch_no_vat:.2f} руб.\n"
        f"Итоговая цена с НДС (22%): {sale_batch_vat:.2f} руб."
    )

    m_eco = re.search(r"(?:РАЗДЕЛ\s*)?ЭКОНОМИЧЕСКИЙ\s+РАСЧ[ЕЁ]Т\s*:?", final_clean, re.IGNORECASE)
    if m_eco:
        return final_clean[:m_eco.start()].rstrip() + "\n\n" + eco_block
    return final_clean.rstrip() + "\n\n" + eco_block


def process_ai_output(
    final_clean: str,
    enterprise_settings: EnterpriseSettings | None = None,
    mass_kg_hint: float | None = None,
) -> Dict[str, Any]:
    """Преобразует сырой текст анализа в поля для вкладок и отображения."""
    final_clean = recalculate_economics_deterministically(
        final_clean, enterprise_settings, mass_kg_hint=mass_kg_hint
    )
    validation_messages: List[Tuple[str, str]] = []
    glossary_found: Dict[str, str] = {}
    otk_items: List[str] = []
    dfr_symbols = DFR_SYMBOLS

    name_match = re.search(r"НАИМЕНОВАНИЕ:\s*(.*)", final_clean, re.IGNORECASE)
    if name_match and not re.match(r"^[A-ZА-Я]{4}\.\d{6}\.\d{3}", name_match.group(1).strip()):
        validation_messages.append(
            ("❌ ОШИБКА: НАРУШЕН ГОСТ 2.109-73 (ОТСУТСТВУЕТ ШИФР)\n", "error")
        )

    size_matches = re.finditer(
        r"Ø?\s*(\d+(?:[.,]\d+)?)\s*([+-]\d+(?:[.,]\d+)?|[hHjJ][sS]?\d+|IT\d+|[A-Z]\d+)",
        final_clean,
        re.IGNORECASE,
    )
    for m in size_matches:
        size_val, tol_val = m.group(1), m.group(2)
        quality_match = re.search(r"(?:[hHjJ][sS]?|IT|[A-Z])([0-9])\b", tol_val, re.IGNORECASE)
        if quality_match:
            otk_items.append(
                f"РАЗМЕР С КВАЛИТЕТОМ: {size_val} {tol_val} (IT{quality_match.group(1)}) -> КОНТРОЛЬ ОТК"
            )
        elif re.search(r"[+-]\s*\d+[.,]\d+", tol_val):
            otk_items.append(f"РАЗМЕР С ДОПУСКОМ: {size_val} {tol_val} -> КОНТРОЛЬ ОТК")

    for sym in dfr_symbols:
        if sym in final_clean:
            validation_messages.append(
                (f"📐 ОБНАРУЖЕН ДОПУСК ФОРМЫ/РАСПОЛОЖЕНИЯ: {sym}\n", "dfr")
            )

    for category, steels in GOST_MATERIAL_DATABASE.items():
        for steel in steels:
            if _steel_mark_mentioned(final_clean, steel):
                validation_messages.append(
                    (f"✅ МАТЕРИАЛ ПОДТВЕРЖДЕН: {steel} ({category})\n", "warning")
                )
                break

    for term, desc in GLOSSARY_DB.items():
        if term.lower() in final_clean.lower():
            glossary_found[term] = desc

    result_parts: List[str] = []
    for msg, _tag in validation_messages:
        result_parts.append(msg)
    if validation_messages:
        result_parts.append("\n" + "-" * 50 + "\n\n")

    body_lines: List[Dict[str, str]] = []
    for line in final_clean.split("\n"):
        lt = line_display_tag(line)
        body_lines.append({"text": line + "\n", "tag": lt})
        result_parts.append(line + "\n")

    result_text = "".join(result_parts)

    tech_content = ""
    tech_match = re.search(
        r"(?:ПОСЛЕДОВАТЕЛЬНОСТЬ|ОПЕРАЦИЙ|ТЕХНОЛОГИЧЕСКИЙ).*?:(.*?)(?=ЭКОНОМИЧЕСКИЙ|РАСШИФРОВКА|НОРМИРОВАНИЕ|$)",
        final_clean,
        re.S | re.I,
    )
    if tech_match:
        tech_content += (
            "ТЕХНОЛОГИЯ (ПОСЛЕДОВАТЕЛЬНОСТЬ):\n" + "=" * 30 + "\n" + tech_match.group(1).strip() + "\n\n"
        )

    modes_match = re.search(
        r"РЕЖИМЫ (?:РЕЗАНИЯ|ОБРАБОТКИ|ЛАЗЕРНОЙ РЕЗКИ|ОБРАБОТКИ\s*/\s*РЕЗАНИЯ):([\s\S]*?)(?=\n[A-ZА-Я\s]+:|$)", final_clean, re.IGNORECASE | re.S
    )
    if modes_match:
        tech_content += (
            "РАСЧЕТНЫЕ РЕЖИМЫ ОБРАБОТКИ / РЕЗАНИЯ:\n" + "=" * 30 + "\n" + modes_match.group(1).strip() + "\n\n"
        )

    norm_match = re.search(
        r"НОРМИРОВАНИЕ ВРЕМЕНИ:?([\s\S]*?)(?=\n[A-ZА-Я\s]{3,}:|$)", final_clean, re.IGNORECASE | re.S
    )
    if norm_match:
        norm_text = norm_match.group(1).strip()
        if norm_text:
            tech_content += (
                "НОРМИРОВАНИЕ ВРЕМЕНИ (To, Tv, Tpz):\n" + "=" * 30 + "\n" + norm_text + "\n\n"
            )

    norming_summary = build_norming_summary(final_clean, enterprise_settings)
    if norming_summary:
        tech_content += norming_summary + "\n\n"

    if "мин" in final_clean.lower() and "НОРМИРОВАНИЕ ВРЕМЕНИ" not in tech_content:
        time_lines = [
            line.strip()
            for line in final_clean.split("\n")
            if "мин" in line.lower() and ":" in line
        ]
        if time_lines:
            tech_content += (
                "НОРМИРОВАНИЕ ВРЕМЕНИ (найдено в тексте):\n"
                + "=" * 30
                + "\n"
                + "\n".join(time_lines)
            )

    otk_text = ""
    if otk_items:
        otk_text = "СПИСОК КРИТИЧЕСКИХ РАЗМЕРОВ ДЛЯ КОНТРОЛЯ:\n" + "=" * 40 + "\n\n"
        for item in otk_items:
            otk_text += f"• {item}\n\n"

    glossary_text = ""
    if glossary_found:
        glossary_text = "НАЙДЕННЫЕ ТЕРМИНЫ И СТАНДАРТЫ:\n\n"
        for term, desc in glossary_found.items():
            glossary_text += f"• {term}: {desc}\n\n"

    return {
        "final_clean": final_clean,
        "result_text": result_text,
        "body_lines": body_lines,
        "tech_text": tech_content,
        "otk_text": otk_text,
        "glossary_text": glossary_text,
        "validation_messages": validation_messages,
    }


def _format_user_answers_block(questions: List[str], answers: List[str]) -> str:
    lines = ["ОТВЕТЫ ПОЛЬЗОВАТЕЛЯ НА УТОЧНЯЮЩИЕ ВОПРОСЫ:\n"]
    for i, q in enumerate(questions):
        a = ""
        if i < len(answers) and answers[i] is not None:
            a = str(answers[i]).strip()
        lines.append(f"ВОПРОС: {q}\nОТВЕТ: {a or '—'}\n")
    return "\n".join(lines) + "\n\n"


def run_drawing_phase1(
    ai_engine,
    image,
    enterprise_settings: EnterpriseSettings | None,
    tech_card_text: str | None,
    economics_context: str = "",
    assembly_parts: List[Tuple[str, Any]] = None,
    assembly_spec: Any = None,
) -> Dict[str, Any]:
    """Этап 1: разбор чертежа + предложение уточняющих вопросов (без итогового отчёта)."""
    es = enterprise_settings or EnterpriseSettings()
    res1, u1, m1, _tech_excerpt, _cp, _lr = ai_engine.run_stage1(
        image, es, tech_card_text, economics_context, assembly_parts, assembly_spec
    )
    questions, uq, mq = ai_engine.propose_clarification_questions(res1, _tech_excerpt)
    prior_usage = _merge_usage(u1, uq)
    api_partial = {
        "usage": prior_usage,
        "summary_ru": _format_api_usage_summary(prior_usage, mq),
        "model": mq,
        "stage1_model": m1,
        "questions_model": mq,
    }
    return {
        "stage1_text": res1,
        "questions": questions,
        "prior_usage": prior_usage,
        "api_usage": api_partial,
    }


def run_drawing_finalize(
    ai_engine,
    res1: str,
    tech_card_text: str | None,
    enterprise_settings: EnterpriseSettings | None,
    questions: List[str],
    answers: List[str],
    prior_usage: Dict[str, Any],
    economics_context: str = "",
    mass_kg_hint: float | None = None,
) -> Dict[str, Any]:
    """Итоговый отчёт по результатам этапа 1 с учётом ответов пользователя."""
    enterprise_settings = enterprise_settings or EnterpriseSettings()
    tech_excerpt = (tech_card_text or "").strip()
    if tech_excerpt:
        tech_excerpt = tech_excerpt[:TECH_CARD_MAX_CHARS]
    clean_prompt, labor_rate = ai_engine._make_clean_prompt(enterprise_settings, tech_excerpt, economics_context)
    user_block = _format_user_answers_block(questions, answers) if questions else ""
    final_clean, u2, m2 = ai_engine.run_stage2(
        res1,
        tech_excerpt,
        clean_prompt,
        labor_rate,
        user_block,
        include_clarif_footer=False,
    )
    merged = _merge_usage(prior_usage, u2)
    api_info = {
        "usage": merged,
        "summary_ru": _format_api_usage_summary(merged, m2),
        "model": m2,
        "stage2_model": m2,
    }
    final_clean, clarification_questions = split_clarifications(final_clean)
    if "ИТОГО ПО ВРЕМЕНИ" not in final_clean.upper():
        summary = build_norming_summary(final_clean, enterprise_settings)
        if summary:
            final_clean = final_clean.rstrip() + "\n\n" + summary

    out = process_ai_output(final_clean, enterprise_settings, mass_kg_hint=mass_kg_hint)
    out["ok"] = True
    out["api_usage"] = api_info
    out["economics_text"] = extract_economics_section(final_clean)
    out["enterprise_settings"] = enterprise_settings.to_dict()
    out["clarification_questions"] = clarification_questions
    return out


def run_drawing_analysis(
    ai_engine,
    image,
    enterprise_settings: EnterpriseSettings | None = None,
    tech_card_text: str | None = None,
    economics_context: str = "",
) -> Dict[str, Any]:
    """Полный цикл: вызов ИИ + постобработка."""
    enterprise_settings = enterprise_settings or EnterpriseSettings()
    final_clean, api_info = ai_engine.analyze_drawing(image, enterprise_settings, tech_card_text, economics_context)
    final_clean, clarification_questions = split_clarifications(final_clean)
    if "ИТОГО ПО ВРЕМЕНИ" not in final_clean.upper():
        summary = build_norming_summary(final_clean, enterprise_settings)
        if summary:
            final_clean = final_clean.rstrip() + "\n\n" + summary

    out = process_ai_output(final_clean, enterprise_settings, mass_kg_hint=mass_kg_hint)
    out["ok"] = True
    out["api_usage"] = api_info
    out["economics_text"] = extract_economics_section(final_clean)
    out["enterprise_settings"] = enterprise_settings.to_dict()
    out["clarification_questions"] = clarification_questions
    return out
