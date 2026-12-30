"""
Профессиональное ТКП (технико-коммерческое предложение) без шаблона .docx.
Вся структура строится программно через python-docx.
"""

from __future__ import annotations

from numbers import Real
from typing import Any, Mapping

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt


FONT_MAIN = "Arial"
FONT_SIZE_BODY_PT = 11
FONT_SIZE_TITLE_PT = 14

COMPANY_TITLE = 'Предприятие (Демо)'
DOC_SUBTITLE = "ТЕХНИКО-КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ"


def _set_run_font(run: Any, *, size_pt: float = FONT_SIZE_BODY_PT, bold: bool | None = None) -> None:
    run.font.name = FONT_MAIN
    run.font.size = Pt(size_pt)
    r = run._element
    rpr = r.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), FONT_MAIN)
    rfonts.set(qn("w:hAnsi"), FONT_MAIN)
    rfonts.set(qn("w:cs"), FONT_MAIN)
    rfonts.set(qn("w:eastAsia"), FONT_MAIN)
    if bold is not None:
        run.bold = bold


def _paragraph_body_spacing(paragraph: Any) -> None:
    paragraph.paragraph_format.space_after = Pt(6)


def _table_apply_grid_style(table: Any) -> None:
    try:
        table.style = "Table Grid"
    except KeyError:
        pass


def _cell_write(cell: Any, text: str, *, size_pt: float = FONT_SIZE_BODY_PT, bold: bool = False) -> None:
    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    run = p.add_run(text)
    _set_run_font(run, size_pt=size_pt, bold=bold)
    _paragraph_body_spacing(p)


def _spacer(doc: Document, n: int = 1) -> None:
    for _ in range(n):
        doc.add_paragraph()


def generate_professional_tkp(data: Mapping[str, Any], output_path: str) -> str:
    """
    Сформировать ТКП и сохранить в output_path.

    data:
        part_name: str
        material: str
        standard: str
        total_cost: число или str — итоговая стоимость
        delivery_time: число или str — срок в днях
        operations: list[dict] — каждый элемент: name, time, cost
    """
    part_name = str(data.get("part_name") or "").strip() or "—"
    material = str(data.get("material") or "").strip() or "—"
    standard = str(data.get("standard") or "").strip() or "—"
    total_cost = data.get("total_cost")
    delivery_time = data.get("delivery_time")
    operations: list[Mapping[str, Any]] = list(data.get("operations") or [])

    if total_cost is None or str(total_cost).strip() == "":
        total_cost_str = "—"
    else:
        if isinstance(total_cost, Real) and not isinstance(total_cost, bool):
            total_cost_str = f"{float(total_cost):g}"
        else:
            total_cost_str = str(total_cost).strip()

    if delivery_time is None or str(delivery_time).strip() == "":
        delivery_str = "—"
    else:
        if isinstance(delivery_time, Real) and not isinstance(delivery_time, bool):
            delivery_str = f"{float(delivery_time):g}"
        else:
            delivery_str = str(delivery_time).strip()

    doc = Document()
    n = doc.styles["Normal"]
    n.font.name = FONT_MAIN
    n.font.size = Pt(FONT_SIZE_BODY_PT)

    # --- Шапка ---
    p_org = doc.add_paragraph()
    p_org.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_org = p_org.add_run(COMPANY_TITLE)
    _set_run_font(r_org, size_pt=FONT_SIZE_TITLE_PT, bold=True)

    p_sub = doc.add_paragraph()
    p_sub.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_sub = p_sub.add_run(DOC_SUBTITLE)
    _set_run_font(r_sub, size_pt=FONT_SIZE_TITLE_PT, bold=True)

    _spacer(doc, 2)

    # --- Блок 1: Сведения об изделии ---
    p_b1 = doc.add_paragraph()
    r_b1 = p_b1.add_run("Сведения об изделии")
    _set_run_font(r_b1, bold=True)
    _paragraph_body_spacing(p_b1)

    _spacer(doc, 1)

    tbl1 = doc.add_table(rows=4, cols=2)
    _table_apply_grid_style(tbl1)
    rows_info = [
        ("Свойство", "Значение"),
        ("Наименование", part_name),
        ("Материал", material),
        ("Стандарт", standard),
    ]
    for i, (prop, val) in enumerate(rows_info):
        row = tbl1.rows[i]
        is_header_row = i == 0
        _cell_write(row.cells[0], prop, bold=is_header_row)
        _cell_write(row.cells[1], val, bold=is_header_row)

    _spacer(doc, 2)

    # --- Блок 2: Технологический процесс ---
    p_b2 = doc.add_paragraph()
    r_b2 = p_b2.add_run("Технологический процесс")
    _set_run_font(r_b2, bold=True)
    _paragraph_body_spacing(p_b2)

    _spacer(doc, 1)

    n_ops = len(operations)
    tbl2 = doc.add_table(rows=1 + max(1, n_ops), cols=4)
    _table_apply_grid_style(tbl2)
    hdr = ("№", "Наименование операции", "Время (мин)", "Стоимость (руб)")
    for j, h in enumerate(hdr):
        _cell_write(tbl2.rows[0].cells[j], h, bold=True)

    if n_ops == 0:
        _cell_write(tbl2.rows[1].cells[0], "—", bold=False)
        _cell_write(tbl2.rows[1].cells[1], "Нет данных", bold=False)
        _cell_write(tbl2.rows[1].cells[2], "—", bold=False)
        _cell_write(tbl2.rows[1].cells[3], "—", bold=False)
    else:
        for idx, op in enumerate(operations, start=1):
            row = tbl2.rows[idx]
            name = str(op.get("name") or "").strip() or "—"
            time_v = op.get("time")
            cost_v = op.get("cost")
            if time_v is None or str(time_v).strip() == "":
                time_s = "—"
            elif isinstance(time_v, Real) and not isinstance(time_v, bool):
                time_s = f"{float(time_v):g}"
            else:
                time_s = str(time_v).strip()
            if cost_v is None or str(cost_v).strip() == "":
                cost_s = "—"
            elif isinstance(cost_v, Real) and not isinstance(cost_v, bool):
                cost_s = f"{float(cost_v):g}"
            else:
                cost_s = str(cost_v).strip()
            _cell_write(row.cells[0], str(idx), bold=False)
            _cell_write(row.cells[1], name, bold=False)
            _cell_write(row.cells[2], time_s, bold=False)
            _cell_write(row.cells[3], cost_s, bold=False)

    _spacer(doc, 2)

    # --- Блок 3: Экономика ---
    p_b3 = doc.add_paragraph()
    r_b3 = p_b3.add_run("Экономические показатели")
    _set_run_font(r_b3, bold=True)
    _paragraph_body_spacing(p_b3)

    _spacer(doc, 1)

    p_ec1 = doc.add_paragraph()
    r1 = p_ec1.add_run(f"Итого стоимость: {total_cost_str} руб")
    _set_run_font(r1)
    _paragraph_body_spacing(p_ec1)

    p_ec2 = doc.add_paragraph()
    r2 = p_ec2.add_run(f"Срок изготовления: {delivery_str} дней")
    _set_run_font(r2)
    _paragraph_body_spacing(p_ec2)

    doc.save(output_path)
    return output_path
