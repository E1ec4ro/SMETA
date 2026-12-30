"""
Плановая калькуляция из экономических параметров формы (без ИИ).
"""
from __future__ import annotations

from decimal import Decimal
from typing import Any, Dict, List, Optional

from economics.economics_bundle_prompt import BUNDLE_VERSION
from economics.planned_calculation_math import (
    format_money_display,
    normalize_planned_calc_totals,
    parse_money,
    planned_calc_bundle_from_llm,
)

VAT_FACTOR = Decimal("1.22")


def _to_float_pct(value: Any) -> Decimal:
    dec = parse_money(value)
    if dec is None:
        return Decimal("0")
    return dec


def _material_line_cost(row: Dict[str, Any]) -> Decimal:
    if not isinstance(row, dict):
        return Decimal("0")
    q = parse_money(row.get("consumption")) or Decimal("0")
    p = parse_money(row.get("price")) or Decimal("0")
    gross = q * p
    vat = str(row.get("vat") or "").strip()
    if vat == "с НДС":
        return gross / VAT_FACTOR
    return gross


def _sum_material_rows(rows: Any) -> Decimal:
    if not isinstance(rows, list):
        return Decimal("0")
    total = Decimal("0")
    for row in rows:
        total += _material_line_cost(row)
    return total


def _service_net_price(row: Dict[str, Any]) -> Decimal:
    if not isinstance(row, dict):
        return Decimal("0")
    p = parse_money(row.get("price")) or Decimal("0")
    vat = str(row.get("vat") or "").strip()
    if vat == "с НДС":
        return p / VAT_FACTOR
    return p


def _sum_service_rows(rows: Any) -> Decimal:
    if not isinstance(rows, list):
        return Decimal("0")
    total = Decimal("0")
    for row in rows:
        if isinstance(row, dict):
            total += _service_net_price(row)
    return total


def _labor_salary_total(norms: Dict[str, Any], labor: Dict[str, Any]) -> Decimal:
    salary_main = parse_money(norms.get("salary_main")) or Decimal("0")
    total = Decimal("0")
    for row in labor.get("salary") or []:
        if not isinstance(row, dict):
            continue
        labor_mm = parse_money(row.get("labor_mm")) or Decimal("0")
        cost_mm = parse_money(row.get("cost_mm"))
        if cost_mm is None:
            cost_mm = salary_main
        total += labor_mm * cost_mm
    return total


def _set_amount(amounts: Dict[str, Any], code: str, value: Optional[Decimal]) -> None:
    if value is None or value == 0:
        return
    amounts[code] = format_money_display(value)


def _build_base_amounts(tables: Dict[str, Any]) -> Dict[str, Any]:
    norms = tables.get("norms") if isinstance(tables.get("norms"), dict) else {}
    materials = tables.get("materials") if isinstance(tables.get("materials"), dict) else {}
    labor = tables.get("labor") if isinstance(tables.get("labor"), dict) else {}
    services = tables.get("services")

    f4 = materials.get("form4") if isinstance(materials.get("form4"), dict) else {}
    s1 = f4.get("section1") if isinstance(f4.get("section1"), list) else []
    s2 = f4.get("section2") if isinstance(f4.get("section2"), list) else []
    f5 = materials.get("form5") if isinstance(materials.get("form5"), list) else []
    f6 = materials.get("form6") if isinstance(materials.get("form6"), list) else []

    m_raw = _sum_material_rows(s1) + _sum_material_rows(s2)
    m_semi = _sum_material_rows(f5)
    m_comp = _sum_material_rows(f6)
    materials_total = m_raw + m_semi + m_comp

    transport_pct = _to_float_pct(norms.get("transport"))
    transport_amt = materials_total * transport_pct / Decimal("100") if materials_total else Decimal("0")

    salary_21 = _labor_salary_total(norms, labor)
    add_pct = _to_float_pct(norms.get("add_salary"))
    salary_22 = salary_21 * add_pct / Decimal("100") if salary_21 else Decimal("0")
    payroll = salary_21 + salary_22

    ins_pct = _to_float_pct(norms.get("insurance")) + _to_float_pct(norms.get("accident"))
    insurance = payroll * ins_pct / Decimal("100") if payroll else Decimal("0")

    oh_prod_pct = _to_float_pct(norms.get("overhead_prod"))
    oh_admin_pct = _to_float_pct(norms.get("overhead_admin"))
    oh_mgmt_pct = _to_float_pct(norms.get("overhead_mgmt"))
    overhead_prod = salary_21 * oh_prod_pct / Decimal("100") if salary_21 else Decimal("0")
    overhead_admin = salary_21 * oh_admin_pct / Decimal("100") if salary_21 else Decimal("0")
    overhead_mgmt = salary_21 * oh_mgmt_pct / Decimal("100") if salary_21 else Decimal("0")

    services_12 = _sum_service_rows(services)
    form7_15 = _sum_service_rows(labor.get("form7"))

    amounts: Dict[str, Any] = {}
    _set_amount(amounts, "1.1", m_raw)
    _set_amount(amounts, "1.2", m_semi)
    _set_amount(amounts, "1.4", m_comp)
    _set_amount(amounts, "1.6", transport_amt)
    _set_amount(amounts, "1.5", form7_15)
    _set_amount(amounts, "2.1", salary_21)
    _set_amount(amounts, "2.2", salary_22)
    _set_amount(amounts, "3", insurance)
    _set_amount(amounts, "8", overhead_prod)
    _set_amount(amounts, "9", overhead_admin)
    _set_amount(amounts, "16", overhead_mgmt)
    _set_amount(amounts, "12", services_12)
    return amounts


def _apply_commercial_and_profit(amounts: Dict[str, Any], norms: Dict[str, Any]) -> Dict[str, str]:
    commercial_pct = _to_float_pct(norms.get("commercial"))
    profit_ext_pct = _to_float_pct(norms.get("profit_ext"))
    profit_own_pct = _to_float_pct(norms.get("profit_own"))

    totals_pass1 = normalize_planned_calc_totals(amounts)
    s13 = parse_money(totals_pass1.get("13"))
    if s13 and commercial_pct:
        amounts["14"] = format_money_display(s13 * commercial_pct / Decimal("100"))

    totals_pass2 = normalize_planned_calc_totals(amounts)
    s17 = parse_money(totals_pass2.get("17"))
    s1 = parse_money(totals_pass2.get("1")) or Decimal("0")
    if s17 is not None and s1 > 0:
        amounts["inc17a"] = format_money_display(s1)
    if s17 is not None:
        inc_a = parse_money(amounts.get("inc17a")) or Decimal("0")
        own_base = s17 - inc_a
        if own_base < 0:
            own_base = Decimal("0")
        profit = inc_a * profit_ext_pct / Decimal("100") + own_base * profit_own_pct / Decimal("100")
        if profit > 0:
            amounts["18"] = format_money_display(profit)

    return normalize_planned_calc_totals(amounts)


def planned_calc_preview_from_economics_bundle(bundle: Dict[str, Any]) -> Dict[str, Any]:
    """Собирает плановую калькуляцию только из tables формы экономики (предпросмотр)."""
    if not isinstance(bundle, dict) or bundle.get("v") != BUNDLE_VERSION:
        raise ValueError("Ожидается economics bundle с v=3")

    tables = bundle.get("tables")
    if not isinstance(tables, dict):
        tables = {}

    existing_pc = bundle.get("planned_calc") if isinstance(bundle.get("planned_calc"), dict) else {}
    norms = tables.get("norms") if isinstance(tables.get("norms"), dict) else {}

    amounts = _build_base_amounts(tables)
    totals = _apply_commercial_and_profit(amounts, norms)

    product_name = str(existing_pc.get("product_name") or bundle.get("fileLabel") or "").strip()
    calc_unit = str(existing_pc.get("calc_unit") or "шт.").strip()
    tech_docs = str(existing_pc.get("tech_docs") or "").strip()

    return planned_calc_bundle_from_llm(product_name, calc_unit, tech_docs, totals)


def planned_calc_preview_from_economics_json(raw: str) -> Dict[str, Any]:
    import json

    data = json.loads(raw or "{}")
    if not isinstance(data, dict):
        raise ValueError("economics_params должен быть JSON-объектом")
    return planned_calc_preview_from_economics_bundle(data)
