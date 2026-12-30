"""
Единый текст отчёта и снимок экономики для согласованности:
отчёт ИИ, плановая калькуляция, ТКП.
"""
from __future__ import annotations

import re
from typing import Any, Dict, List, Optional

from core.enterprise_settings import EnterpriseSettings
from economics.planned_calculation_math import format_money_display, parse_money
from core.utils import (
    _tcp_build_commercial_table_rows,
    _tcp_extract_part_name,
    _tcp_subject_fields,
    build_economic_rows_from_report,
    extract_economics_section,
)


def _has_economics_block(text: str) -> bool:
    return bool(re.search(r"ЭКОНОМИЧЕСКИЙ\s+РАСЧ", text or "", re.IGNORECASE))


def build_canonical_report_text(
    final_clean: str,
    economics_text: str = "",
    user_clarifications: Optional[List[str]] = None,
) -> str:
    """Один текст отчёта для экспортов и плановой калькуляции (без баннеров валидации)."""
    parts: List[str] = []
    base = (final_clean or "").strip()
    if base:
        parts.append(base)
    eco = (economics_text or "").strip()
    if eco:
        if not _has_economics_block(base):
            parts.append("ЭКОНОМИЧЕСКИЙ РАСЧЕТ\n" + eco)
        elif eco not in base:
            parts.append("ЭКОНОМИЧЕСКИЙ РАСЧЕТ\n" + eco)
    clar = [str(x).strip() for x in (user_clarifications or []) if str(x).strip()]
    if clar:
        parts.append(
            "Уточнения пользователя в текущей сессии:\n"
            + "\n".join(f"{i + 1}) {c}" for i, c in enumerate(clar))
        )
    return "\n\n".join(parts).strip()


def build_economics_snapshot(
    final_clean: str,
    *,
    drawing_filename: str = "",
    enterprise_settings: EnterpriseSettings | None = None,
    economics_text: str = "",
) -> Dict[str, Any]:
    """Снимок сумм и предмета — один раз после анализа, для ТКП и плановой калькуляции."""
    eco = (economics_text or "").strip() or extract_economics_section(final_clean)
    canonical = build_canonical_report_text(final_clean, eco)
    part = _tcp_extract_part_name(canonical)
    subj = _tcp_subject_fields(canonical, part, drawing_filename)
    if drawing_filename:
        from pathlib import Path

        stem = Path(drawing_filename).stem
        if stem:
            subj["designation"] = stem
        subj["name"] = "—"

    commercial_rows = _tcp_build_commercial_table_rows(canonical, subj)
    appendix_rows = [
        {"Параметр": str(r.get("Параметр", "")), "Значение": str(r.get("Значение", ""))}
        for r in build_economic_rows_from_report(canonical)[:48]
    ]
    return {
        "subject": subj,
        "commercial_rows": commercial_rows,
        "appendix_rows": appendix_rows,
        "planned_amounts_hints": _commercial_rows_to_planned_hints(commercial_rows),
    }


def _commercial_rows_to_planned_hints(
    commercial_rows: List[List[str]],
) -> Dict[str, str]:
    """Сопоставление строк ТКП со статьями бланка плановой калькуляции."""
    hints: Dict[str, str] = {}
    for row in commercial_rows or []:
        if len(row) < 3:
            continue
        article = (row[0] or "").lower()
        sum_raw = (row[2] or "").strip()
        if not sum_raw or sum_raw == "—":
            continue
        code: str | None = None
        if "материал" in article:
            code = "1.1"
        elif "труд" in article:
            code = "2.1"
        elif "инструмент" in article or "расходник" in article:
            code = "5"
        elif "накладн" in article:
            code = "8"
        elif "полная себестоимость" in article or "производственн" in article:
            code = "13"
        elif "прибыл" in article:
            code = "18"
        elif "итоговая" in article:
            code = "19"
        if code:
            dec = parse_money(sum_raw)
            hints[code] = format_money_display(dec) if dec is not None else sum_raw
    return hints


def economics_snapshot_prompt_block(
    snapshot: Dict[str, Any] | None,
    economics_params_prompt: str = "",
) -> str:
    if not snapshot:
        return economics_params_prompt or ""
    lines = [
        "ЕДИНЫЙ РАСЧЁТ СИСТЕМЫ (суммы должны совпасть с отчётом, ТКП и плановой калькуляцией):"
    ]
    for row in snapshot.get("commercial_rows") or []:
        if len(row) >= 3 and row[2] and row[2] != "—":
            lines.append(f"  • {row[0]}: {row[2]} руб. — {row[1]}")
    hints = snapshot.get("planned_amounts_hints") or {}
    if hints:
        lines.append("Соответствие статьям бланка плановой калькуляции:")
        for code, val in sorted(hints.items()):
            lines.append(f"  — строка {code}: {val} руб.")
    if economics_params_prompt:
        lines.append("")
        lines.append(economics_params_prompt.strip())
    return "\n".join(lines)


def apply_planned_amount_hints(
    amounts: Dict[str, Any],
    hints: Dict[str, str],
) -> Dict[str, Any]:
    """Подставляет суммы из единого снимка, если в JSON ИИ пусто или сильное расхождение."""
    if not hints:
        return amounts
    out = dict(amounts or {})
    for code, hint_val in hints.items():
        hint_dec = parse_money(hint_val)
        if hint_dec is None:
            continue
        cur_dec = parse_money(out.get(code))
        if cur_dec is None or abs(cur_dec - hint_dec) > hint_dec * 0.05 + 1:
            out[code] = f"{hint_dec:.2f}"
    return out


def enrich_analyze_payload(
    payload: Dict[str, Any],
    *,
    final_clean: str,
    drawing_filename: str = "",
    enterprise_settings: Dict[str, Any] | None = None,
    user_clarifications: Optional[List[str]] = None,
) -> None:
    """Добавляет в ответ analyze поля canonical_report и economics_snapshot."""
    es_dict = enterprise_settings or payload.get("enterprise_settings") or {}
    es = EnterpriseSettings.from_dict(es_dict)

    eco_text = (payload.get("economics") or "").strip()
    canonical = build_canonical_report_text(
        final_clean, eco_text, user_clarifications=user_clarifications
    )
    snapshot = build_economics_snapshot(
        final_clean,
        drawing_filename=drawing_filename,
        enterprise_settings=es,
        economics_text=eco_text,
    )
    payload["canonical_report"] = canonical
    payload["economics_snapshot"] = snapshot
