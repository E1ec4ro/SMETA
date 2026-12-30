"""
Текстовое представление JSON комплекта «Экономические параметры» (демо, v=3) для промпта ИИ.
"""
from __future__ import annotations

import json
from typing import Any, Dict, List, Optional

BUNDLE_VERSION = 3

_NORM_LABELS: Dict[str, str] = {
    "salary_main": "Основная заработная плата (руб./мес)",
    "add_salary": "Дополнительная заработная плата и надбавки (%)",
    "insurance": "Страховые взносы (%)",
    "accident": "Взносы на травматизм (%)",
    "overhead_prod": "Общепроизводственные расходы (%)",
    "overhead_admin": "Общехозяйственные расходы (%)",
    "overhead_mgmt": "Административно-управленческие (%)",
    "transport": "Транспортно-заготовительные (%)",
    "commercial": "Коммерческие расходы (%)",
    "profit_ext": "Прибыль по привнесённым затратам (%)",
    "profit_own": "Прибыль по собственным затратам (%)",
}


def _s(val: Any) -> str:
    if val is None:
        return ""
    return str(val).strip()


def _append_material_rows(lines: List[str], title: str, rows: Any) -> None:
    if not isinstance(rows, list) or not rows:
        return
    lines.append(title)
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            continue
        name = _s(row.get("name"))
        if not name and not any(_s(row.get(k)) for k in ("unit", "consumption", "price", "supplier")):
            continue
        lines.append(
            f"  {i}. {_s(row.get('name'))} | ед.: {_s(row.get('unit'))} | расход: {_s(row.get('consumption'))} "
            f"| цена: {_s(row.get('price'))} | НДС: {_s(row.get('vat'))} | документы: {_s(row.get('docs'))} "
            f"| поставщик: {_s(row.get('supplier'))}"
        )


def _append_labor_salary(lines: List[str], rows: Any) -> None:
    if not isinstance(rows, list) or not rows:
        return
    lines.append("Таблица: оплата труда (расчёт)")
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            continue
        if not any(_s(row.get(k)) for k in ("work", "worker", "labor_mm", "cost_mm", "note")):
            continue
        lines.append(
            f"  {i}. работа: {_s(row.get('work'))} | исполнитель: {_s(row.get('worker'))} "
            f"| трудоёмкость мин: {_s(row.get('labor_mm'))} | затраты руб: {_s(row.get('cost_mm'))} "
            f"| примечание: {_s(row.get('note'))}"
        )


def _append_simple_price_table(lines: List[str], title: str, rows: Any) -> None:
    if not isinstance(rows, list) or not rows:
        return
    lines.append(title)
    for i, row in enumerate(rows, 1):
        if not isinstance(row, dict):
            continue
        if not any(_s(row.get(k)) for k in ("name", "price", "org", "docs")):
            continue
        lines.append(
            f"  {i}. {_s(row.get('name'))} | цена: {_s(row.get('price'))} | НДС: {_s(row.get('vat'))} "
            f"| документы: {_s(row.get('docs'))} | организация: {_s(row.get('org'))}"
        )


def economics_bundle_json_to_prompt(raw: Optional[str], max_chars: int) -> str:
    """
    Преобразует JSON из поля Form economics_params в компактный русскоязычный блок для LLM.
    """
    if not raw or not str(raw).strip():
        return ""
    try:
        data = json.loads(str(raw))
    except json.JSONDecodeError:
        return ""
    if not isinstance(data, dict) or data.get("v") != BUNDLE_VERSION:
        return ""

    lines: List[str] = [
        "ЭКОНОМИЧЕСКИЕ ПАРАМЕТРЫ И СПРАВОЧНИК ТАРИФОВ ПРЕДПРИЯТИЯ:",
        "ВАЖНОЕ ПРАВИЛО РАЗДЕЛЕНИЯ ДАННЫХ:",
        "- Блок 'Нормативы и коэффициенты (%)' (ФОТ, страховые, ОПР/ОХР/АУР, прибыль) и 'Прайс-лист материалов' — ОБЯЗАТЕЛЬНЫ к применению по подходящей к чертежу марке.",
        "- Таблицы 'Материалы (форма 5)' (тара/ложемент), 'Услуги/работы (форма 7)' (покрытия, термообработка) и 'Услуги сторонних организаций' (УЗК, испытания) — это СПРАВОЧНИК РАСЦЕНОК, а НЕ список обязательных затрат!",
        "- Включай покрытие (Хим.Окс и др.), термообработку, УЗК или индивидуальный деревянный ложемент в расчёт ТОЛЬКО при наличии ПРЯМОГО требования на текущем чертеже (в ТТ или штампе) или в ТК. Если в ТТ чертежа нет УЗК, нет покрытия и деталь простая/нехрупкая (например, плоская пластина Ra 6.3, H12) — НЕ добавляй эти фиктивные услуги и дорогой ложемент (для простой групповой упаковки бери 5–20 руб./шт., а не 450 руб.).",
    ]
    mode = _s(data.get("mode"))
    if mode:
        lines.append(f"Режим заполнения формы: {mode}")
    fl = data.get("fileLabel")
    if fl:
        lines.append(f"Метка файла/калькуляции: {_s(fl)}")

    norms = data.get("tables", {}).get("norms") if isinstance(data.get("tables"), dict) else None
    if isinstance(norms, dict) and any(_s(norms.get(k)) for k in _NORM_LABELS):
        lines.append("Нормативы и коэффициенты (%):")
        lines.append("  (СТРОГО: Проценты ОПР, ОХР и АУР начисляются только на фонд оплаты труда основных рабочих, НЕ на материалы!)")
        for key, label in _NORM_LABELS.items():
            val = _s(norms.get(key))
            if val:
                lines.append(f"  {label}: {val}")

    tables = data.get("tables")
    if isinstance(tables, dict):
        mats = tables.get("materials")
        if isinstance(mats, dict):
            f4 = mats.get("form4")
            if isinstance(f4, dict):
                _append_material_rows(lines, "Материалы (форма 4), раздел 1:", f4.get("section1"))
                _append_material_rows(lines, "Материалы (форма 4), раздел 2:", f4.get("section2"))
            _append_material_rows(lines, "Справочник тары/упаковки (форма 5 — применять только при необходимости по габаритам/точности детали):", mats.get("form5"))
            _append_material_rows(lines, "Возвратные отходы / стружка (форма 6):", mats.get("form6"))

        lab = tables.get("labor")
        if isinstance(lab, dict):
            _append_labor_salary(lines, lab.get("salary"))
            _append_simple_price_table(lines, "Справочник расценок на покрытия и ТО (форма 7 — включать ТОЛЬКО если указано в КД/ТТ):", lab.get("form7"))

        _append_simple_price_table(lines, "Справочник расценок сторонних услуг и испытаний (включать ТОЛЬКО при прямом требовании УЗК/испытаний в ТТ чертежа):", tables.get("services"))

    pc = data.get("planned_calc")
    if isinstance(pc, dict):
        pn = _s(pc.get("product_name"))
        cu = _s(pc.get("calc_unit"))
        td = _s(pc.get("tech_docs"))
        if pn or cu or td:
            lines.append("Плановая калькуляция (шапка):")
            if pn:
                lines.append(f"  Наименование продукции: {pn}")
            if cu:
                lines.append(f"  Единица измерения: {cu}")
            if td:
                lines.append(f"  Техническая документация: {td}")
        totals = pc.get("totals")
        if isinstance(totals, dict) and totals:
            lines.append("Плановая калькуляция (строки, руб. и показатели по кодам):")
            for code in sorted(totals.keys(), key=lambda x: str(x)):
                val = _s(totals.get(code))
                if val:
                    lines.append(f"  код {code}: {val}")

    out = "\n".join(lines).strip()
    if not out:
        return ""
    if len(out) > max_chars:
        out = (
            out[: max_chars - 120].rstrip()
            + "\n[... фрагмент экономических параметров обрезан по лимиту ECONOMICS_BUNDLE_MAX_CHARS ...]"
        )
    return out
