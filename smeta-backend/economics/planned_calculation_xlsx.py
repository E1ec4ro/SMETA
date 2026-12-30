"""
Excel «Плановая калькуляция затрат» в визуальной форме эталонного бланка.
"""
from __future__ import annotations

import io
import logging
import re
from typing import Any, Dict, List, Optional

from openpyxl import Workbook
from openpyxl.drawing.image import Image as XLImage
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter

from economics.planned_calculation_math import parse_money
from economics.planned_calculation_rows import planned_calc_row_specs

_log = logging.getLogger(__name__)

THIN = Side(style="thin", color="000000")
MED_BLUE = Side(style="medium", color="003399")
FOOTNOTE_FONT = Font(name="Calibri", size=8)
BODY_FONT = Font(name="Calibri", size=10)
HDR_FONT = Font(name="Calibri", size=10, bold=True)
TITLE_FONT = Font(name="Calibri", size=12, bold=True)

FOOTNOTES: List[str] = [
    "¹ Топливо и энергия на технологические цели — по данным калькуляции и нормативам, приведённым в отчёте ИИ.",
    "² Затраты на специальное оборудование для научных (экспериментальных) работ — при наличии в отчёте.",
    "³ Затраты по работам (услугам) сторонних организаций — по строкам отчёта ИИ.",
    "⁴ Проценты по кредитам — при наличии в отчёте.",
    "⁵ Административно-управленческие расходы — по данным отчёта ИИ.",
]


def _make_watermark_png() -> Optional[bytes]:
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return None
    w, h = 700, 500
    img = Image.new("RGBA", (w, h), (255, 255, 255, 0))
    draw = ImageDraw.Draw(img, "RGBA")
    try:
        font = ImageFont.truetype("arial.ttf", 72)
    except Exception:
        font = ImageFont.load_default()
    text = "Страница 1"
    timg = Image.new("RGBA", (400, 120), (255, 255, 255, 0))
    td = ImageDraw.Draw(timg)
    td.text((10, 10), text, font=font, fill=(210, 210, 210, 85))
    timg = timg.rotate(-35, expand=True)
    img.paste(timg, ((w - timg.width) // 2, (h - timg.height) // 2), timg)
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()


def _apply_table_borders(ws, r0: int, r1: int, c0: int = 1, c1: int = 3) -> None:
    for rr in range(r0, r1 + 1):
        for cc in range(c0, c1 + 1):
            top = MED_BLUE if rr == r0 else THIN
            bottom = MED_BLUE if rr == r1 else THIN
            left = MED_BLUE if cc == c0 else THIN
            right = MED_BLUE if cc == c1 else THIN
            ws.cell(row=rr, column=cc).border = Border(
                top=top, bottom=bottom, left=left, right=right
            )


def write_planned_calculation_xlsx(path: str, bundle: Dict[str, Any]) -> None:
    if not isinstance(bundle, dict) or bundle.get("v") != 3:
        raise ValueError("Ожидается planned_calc с v=3")

    totals = bundle.get("totals") or {}
    if not isinstance(totals, dict):
        totals = {}

    wb = Workbook()
    ws = wb.active
    ws.title = "Калькуляция"

    specs = planned_calc_row_specs()
    r = 1

    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
    c = ws.cell(row=r, column=1, value="Плановая калькуляция затрат")
    c.font = TITLE_FONT
    c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
    ws.row_dimensions[r].height = 28
    r += 1

    def meta_row(label: str, value: str) -> None:
        nonlocal r
        ws.cell(row=r, column=1, value=label).font = BODY_FONT
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws.merge_cells(start_row=r, start_column=2, end_row=r, end_column=3)
        vcell = ws.cell(row=r, column=2, value=value or "")
        vcell.font = BODY_FONT
        vcell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws.row_dimensions[r].height = 36
        r += 1

    meta_row("Наименование товара, работы, услуги", str(bundle.get("product_name") or ""))
    meta_row(
        "Калькуляционная единица (штука, комплект, единица работы (услуги), иное)",
        str(bundle.get("calc_unit") or ""),
    )
    meta_row(
        "Техническая документация (при наличии) (ТУ, ТЗ, КД, ГОСТ, иное)",
        str(bundle.get("tech_docs") or ""),
    )

    ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=2)
    rub = ws.cell(row=r, column=3, value="(руб.)")
    rub.font = BODY_FONT
    rub.alignment = Alignment(horizontal="right", vertical="center")
    r += 1

    hdr_top = r
    for col, title in enumerate(("№№ строк", "Наименование статей калькуляции", "Всего"), start=1):
        cell = ws.cell(row=r, column=col, value=title)
        cell.font = HDR_FONT
        cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
        cell.fill = PatternFill("solid", fgColor="E8EEF7")
    r += 1

    for col, sub in enumerate(("1", "2", "3"), start=1):
        cell = ws.cell(row=r, column=col, value=sub)
        cell.font = Font(name="Calibri", size=9, italic=True)
        cell.alignment = Alignment(horizontal="center", vertical="center")
        cell.fill = PatternFill("solid", fgColor="F2F4F8")
    r += 1

    first_data_row = r
    money_format = "#,##0.00"

    for spec in specs:
        ws.cell(row=r, column=1, value=spec.col_a if spec.col_a else None).font = BODY_FONT
        ws.cell(row=r, column=1).alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)

        b = ws.cell(row=r, column=2, value=spec.label)
        b.font = BODY_FONT
        ind = 2 if spec.muted else 0
        b.alignment = Alignment(horizontal="left", vertical="center", wrap_text=True, indent=ind)

        ccell = ws.cell(row=r, column=3)
        ccell.font = BODY_FONT
        ccell.alignment = Alignment(horizontal="right", vertical="center")

        if not spec.skip_value:
            raw = str(totals.get(spec.code) or "").strip()
            raw_norm = re.sub(r"\s+", "", raw)
            num = parse_money(raw_norm) if raw_norm else None
            if num is not None:
                ccell.value = float(num)
                ccell.number_format = money_format
            elif spec.code == "4" and not raw:
                ccell.value = "-"
            elif raw in {"—", "-", "–"}:
                ccell.value = "-"
            elif raw:
                ccell.value = raw
        r += 1

    last_data_row = r - 1
    _apply_table_borders(ws, hdr_top, last_data_row, 1, 3)

    ws.column_dimensions["A"].width = 10
    ws.column_dimensions["B"].width = 62
    ws.column_dimensions["C"].width = 18

    r += 1
    for fn in FOOTNOTES:
        ws.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3)
        cell = ws.cell(row=r, column=1, value=fn)
        cell.font = FOOTNOTE_FONT
        cell.alignment = Alignment(horizontal="left", vertical="top", wrap_text=True)
        ws.row_dimensions[r].height = 26
        r += 1

    wm = _make_watermark_png()
    if wm:
        try:
            xl_img = XLImage(io.BytesIO(wm))
            anchor_row = first_data_row + max(0, (last_data_row - first_data_row) // 3)
            xl_img.anchor = f"{get_column_letter(2)}{anchor_row}"
            ws.add_image(xl_img)
        except Exception as e:
            _log.warning("watermark skipped: %s", e)

    wb.save(path)
