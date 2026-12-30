from __future__ import annotations

import re
from decimal import ROUND_HALF_UP, Decimal
from typing import Any, Dict, List, Optional

from economics.planned_calculation_rows import amount_codes

from decimal import Decimal, ROUND_HALF_UP
from pydantic import BaseModel, Field
from typing import List, Optional

Q = Decimal("0.01")
VAT_RATE = Decimal("0.22")

class SmetaItemInput(BaseModel):
    code: str = Field(..., description="Код статьи расходов")
    amount: Decimal = Field(..., ge = Decimal("0.00"), description = "Сумма статьи в рублях")

class SmetaCalculationResult(BaseModel):
    total_net: Decimal = Field(..., description="Итого без НДС")
    vat_amount: Decimal = Field(..., description="Сумма НДС 20%")
    grand_total: Decimal = Field(..., description="Итого с НДС")

def _to_money(val: Decimal) -> Decimal:
    return val.quantize(Q, rounding=ROUND_HALF_UP)

def _to_dec(x: Optional[Decimal]) -> Optional[Decimal]:
    if x is None:
        return None
    return x.quantize(Q, rounding=ROUND_HALF_UP)

def calculate_subtotal_strictly(items: List[SmetaItemInput]) -> SmetaCalculationResult:
    total_net = Decimal("0.00")
    
    for item in items:
        total_net += item.amount

    total_net = _to_money(total_net)
    vat_amount = _to_money(total_net * Decimal("0.20"))
    grand_total = total_net + vat_amount

    return SmetaCalculationResult(
        total_net = total_net,
        vat_amount = vat_amount,
        grand_total = grand_total
    )

def parse_money(value: Any) -> Optional[Decimal]:

    if value is None:
        return None
    s = str(value).strip()
    if not s or s in {"—", "-", "–", "н/д", "Н/Д"}:
        return None
    s = s.replace("\u00a0", " ").replace(" ", "")
    s = re.sub(r"(?i)\s*руб\.?\s*$", "", s).strip()
    if not s:
        return None

    if re.match(r"^\d{1,3}(,\d{3})+(\.\d+)?$", s) or re.match(r"^\d{1,3}(,\d{3})*\.\d+$", s):
        s = s.replace(",", "")
    neg = False
    if s.startswith("(") and s.endswith(")"):
        neg = True
        s = s[1:-1].strip()
    if "," in s and "." in s:
        s = s.replace(".", "").replace(",", ".")
    elif "," in s and s.count(",") == 1 and re.search(r",\d{1,2}$", s):
        s = s.replace(",", ".")
    else:
        s = s.replace(",", "")
    try:
        v = Decimal(s)
    except Exception:
        return None
    if neg:
        v = -v
    if not v.is_finite():
        return None
    return _to_dec(v)


def format_money_display(value: Optional[Decimal]) -> str:
    if value is None:
        return ""
    v = _to_dec(value)
    if v is None:
        return ""
    s = f"{v:,.2f}"
    return s


def _sum_keys(totals: Dict[str, Decimal], keys: List[str]) -> Decimal:
    acc = Decimal("0")
    for k in keys:
        v = totals.get(k)
        if v is not None:
            acc += v
    return _to_dec(acc) or Decimal("0")


def normalize_planned_calc_totals(raw_amounts: Dict[str, Any]) -> Dict[str, str]:

    totals: Dict[str, Decimal] = {}
    for code in amount_codes():
        totals[code] = parse_money(raw_amounts.get(code))

    def nz(v: Optional[Decimal]) -> Decimal:
        return v if v is not None else Decimal("0")

    sub_1 = _sum_keys(totals, [f"1.{i}" for i in range(1, 11)])
    if sub_1 != 0:
        totals["1"] = sub_1

    sub_2 = nz(totals.get("2.1")) + nz(totals.get("2.2"))
    if totals.get("2") is None and (totals.get("2.1") is not None or totals.get("2.2") is not None):
        totals["2"] = _to_dec(sub_2)

    sub_4 = nz(totals.get("4.1")) + nz(totals.get("4.2"))
    if totals.get("4") is None and (totals.get("4.1") is not None or totals.get("4.2") is not None):
        totals["4"] = _to_dec(sub_4) if sub_4 != 0 else None

    keys_1_12 = ["1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "11", "12"]
    totals["13"] = _sum_keys(totals, keys_1_12)

    totals["17"] = _to_dec(
        nz(totals.get("13")) + nz(totals.get("14")) + nz(totals.get("15")) + nz(totals.get("16"))
    )

    a17 = totals.get("17")
    inc_a = totals.get("inc17a")
    inc_b = totals.get("inc17b")
    if a17 is not None:
        if inc_a is not None and inc_b is None:
            rest = _to_dec(a17 - inc_a)
            totals["inc17b"] = rest if rest is not None and rest >= 0 else inc_b
        elif inc_b is not None and inc_a is None:
            rest = _to_dec(a17 - inc_b)
            totals["inc17a"] = rest if rest is not None and rest >= 0 else inc_a
        elif inc_a is not None and inc_b is not None:
            s = _to_dec(inc_a + inc_b)
            if s is not None and a17 is not None and abs(s - a17) > Decimal("1.00"):
                totals["inc17b"] = _to_dec(a17 - inc_a)

    totals["19"] = _to_dec(nz(totals.get("17")) + nz(totals.get("18")))

    if totals.get("19") is not None:
        totals["20"] = _to_dec(totals["19"] * VAT_RATE)
    if totals.get("19") is not None and totals.get("20") is not None:
        totals["21"] = _to_dec(totals["19"] + totals["20"])

    out: Dict[str, str] = {}
    for code in amount_codes():
        v = totals.get(code)
        out[code] = format_money_display(v) if v is not None else ""
    return out


def planned_calc_bundle_from_llm(
    product_name: str,
    calc_unit: str,
    tech_docs: str,
    amounts: Dict[str, Any],
) -> Dict[str, Any]:
    cleaned_amounts = {str(k).strip(): v for k, v in (amounts or {}).items() if str(k).strip()}
    totals_str = normalize_planned_calc_totals(cleaned_amounts)
    return {
        "v": 3,
        "product_name": (product_name or "").strip(),
        "calc_unit": (calc_unit or "").strip(),
        "tech_docs": (tech_docs or "").strip(),
        "totals": totals_str,
    }
