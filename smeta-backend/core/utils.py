from typing import Any
import io
import os
import re
from datetime import datetime
from pathlib import Path

from core.enterprise_settings import EnterpriseSettings

# Удаление смайликов и эмодзи из текста ТКП (значки валидации и пр. в ответе ИИ)
_TCP_EMOJI_RE = re.compile(
    "["
    "\U0001F300-\U0001FAFF"  # символы и пиктограммы
    "\U00002600-\U000027BF"  # прочие символы и dingbats (в т.ч. ✅)
    "\U00002300-\U000023FF"  # технические символы
    "\U0001F1E6-\U0001F1FF"  # флаги (региональные индикаторы)
    "\U0001F3FB-\U0001F3FF"  # модификаторы тона кожи
    "\U0000200D"             # zero-width joiner
    "\U0000FE0F"             # variation selector-16
    "]+",
    flags=re.UNICODE,
)


def _tcp_strip_emojis(s: str) -> str:
    if not s:
        return s
    t = _TCP_EMOJI_RE.sub("", s)
    for ch in ("\u200d", "\ufe0f", "\u2060"):
        t = t.replace(ch, "")
    t = re.sub(r" +", " ", t)
    t = re.sub(r"\n{3,}", "\n\n", t)
    return t


def _tcp_strip_gost_mentions(s: str) -> str:
    """Убирает из текста ТКП строки с упоминанием ГОСТ (по запросу — без НД в теле предложения)."""
    if not s:
        return s
    lines_out: list[str] = []
    for line in s.split("\n"):
        if re.search(r"ГОСТ|GOST|ОСТ\s+\d", line, re.IGNORECASE):
            continue
        lines_out.append(line)
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines_out)).strip()


def _tcp_scrub_gost_cell(s: str, max_len: int = 200) -> str:
    """Укорачивает ячейку таблицы, убирая явные отсылки к ГОСТ/ОСТ."""
    if not s or not str(s).strip():
        return "—"
    t = str(s)
    t = re.sub(r"\(?\s*ГОСТ[^)]*\)?", "", t, flags=re.IGNORECASE)
    t = re.sub(r"\bОСТ\s+[\d.]+[-–—\d.]*\b", "", t, flags=re.IGNORECASE)
    t = re.sub(r"\s+", " ", t).strip(" ,;.—-")
    return (t[:max_len] if t else "—")


def save_to_word(content, image=None, title='ОТЧЕТ', filename='Report.docx'):
    from docx import Document
    from docx.shared import Pt

    doc = Document()
    doc.add_heading(title, 0)
    
    if image:
        try:
            img_byte_arr = io.BytesIO()
            image.save(img_byte_arr, format='PNG')
            img_byte_arr.seek(0)
            doc.add_picture(img_byte_arr, width=Pt(450))
            doc.add_paragraph("\n")
        except Exception as e:
            print(f"Ошибка при добавлении изображения в Word: {e}")

    # Добавляем содержимое
    if isinstance(content, str):
        doc.add_paragraph(content)
    else:
        for line in content.split('\n'):
            p = doc.add_paragraph(line)
            if '=' in line or '[' in line:
                p.runs[0].bold = True
                
    doc.save(filename)
    return filename

def save_to_excel(data, filename='Data.xlsx'):
    if data:
        import pandas as pd

        df = pd.DataFrame(data)
        df.to_excel(filename, index=False)
        return filename
    return None

def extract_economics_section(content: str) -> str:
    """Текст блока ЭКОНОМИЧЕСКИЙ РАСЧЕТ из отчёта ИИ (без заголовка). Пустая строка, если блок не найден."""
    econ_match = re.search(
        r"ЭКОНОМИЧЕСКИЙ РАСЧЕТ:?([\s\S]*?)(?=\n[A-ZА-Я\s]+:|$)", content, re.IGNORECASE
    )
    if not econ_match:
        return ""
    return econ_match.group(1).strip()


def build_economic_rows_from_report(content: str) -> list:
    """Строки для листа Excel из блока экономического расчёта (как в десктопе)."""
    block = extract_economics_section(content)
    data = []
    if block:
        for l in block.split("\n"):
            if ":" in l:
                k, v = l.split(":", 1)
                data.append({"Параметр": k.strip(), "Значение": v.strip()})
    if not data:
        for line in content.split("\n"):
            if ":" in line and any(char.isdigit() for char in line):
                k, v = line.split(":", 1)
                if len(k.strip()) < 50:
                    data.append({"Параметр": k.strip(), "Значение": v.strip()})
    return data


def extract_norming_data(content, enterprise_settings=None):
    settings = enterprise_settings or EnterpriseSettings()
    labor_rate = settings.effective_labor_cost_per_hour()
    norm_data = []
    # Ищем по шаблону: любая строка, где есть название операции, двоеточие и число (минуты)
    time_pattern = r"([\w\sА-Яа-я]+):\s*([\d,.]+)\s*мин"
    time_matches = re.findall(time_pattern, content, re.IGNORECASE)
    
    if time_matches:
        for op, time_val in time_matches:
            try:
                t_min = float(time_val.replace(",", "."))
                norm_data.append({
                    "Операция": op.strip(),
                    "Время (мин)": t_min,
                    "Ставка труда (руб/час)": round(labor_rate, 2),
                    "Себестоимость труда (руб)": round((t_min / 60) * labor_rate, 2)
                })
            except ValueError:
                continue
                
    if not norm_data:
        norm_match = re.search(r"НОРМИРОВАНИЕ ВРЕМЕНИ:?([\s\S]*?)(?=\n[A-ZА-Я\s]{3,}:|$)", content, re.IGNORECASE | re.S)
        if norm_match:
            lines = norm_match.group(1).strip().split('\n')
            for line in lines:
                if ":" in line:
                    parts = line.split(":", 1)
                    op = parts[0]
                    times = parts[1]
                    to = re.search(r"To[=\s]*(\d+(?:[.,]\d+)?)", times)
                    tv = re.search(r"Tv[=\s]*(\d+(?:[.,]\d+)?)", times)
                    tpz = re.search(r"Tpz[=\s]*(\d+(?:[.,]\d+)?)", times)
                    t_sht_match = re.search(r"Тшт[=\s]*(\d+(?:[.,]\d+)?)", times, re.IGNORECASE)
                    
                    to_val = float(to.group(1).replace(",", ".")) if to else 0
                    tv_val = float(tv.group(1).replace(",", ".")) if tv else 0
                    tpz_val = float(tpz.group(1).replace(",", ".")) if tpz else 0
                    
                    t_sht = (
                        float(t_sht_match.group(1).replace(",", "."))
                        if t_sht_match
                        else to_val + tv_val
                    )
                    if t_sht == 0 and ("мин" in times):
                        only_min = re.search(r"(\d+(?:[.,]\d+)?)\s*мин", times)
                        if only_min:
                            t_sht = float(only_min.group(1).replace(",", "."))

                    if t_sht > 0 or tpz_val > 0:
                        cost = (t_sht / 60) * labor_rate
                        norm_data.append({
                            "Операция": op.strip(),
                            "To (мин)": to_val,
                            "Tv (мин)": tv_val,
                            "Tpz (мин)": tpz_val,
                            "Тшт (мин)": t_sht,
                            "Ставка труда (руб/час)": round(labor_rate, 2),
                            "Себестоимость труда (руб)": round(cost, 2)
                        })
    return norm_data


def build_norming_summary(content, enterprise_settings=None):
    """Понятная расшифровка и итог по времени для отчёта и вкладки технологии."""
    settings = enterprise_settings or EnterpriseSettings()
    rows = extract_norming_data(content, settings)
    if not rows:
        return ""

    operation_rows = [
        row for row in rows
        if not str(row.get("Операция", "")).strip().lower().startswith(("итог", "всего", "суммар", "общее"))
    ]
    if not operation_rows:
        operation_rows = rows

    total_t_sht = 0.0
    total_tpz = 0.0
    total_cost = 0.0
    for row in operation_rows:
        total_t_sht += float(row.get("Тшт (мин)", row.get("Время (мин)", 0)) or 0)
        total_tpz += float(row.get("Tpz (мин)", 0) or 0)
        total_cost += float(row.get("Себестоимость труда (руб)", 0) or 0)

    total_time = total_t_sht + total_tpz
    labor_rate = settings.effective_labor_cost_per_hour()
    return (
        "РАСШИФРОВКА НОРМИРОВАНИЯ ВРЕМЕНИ:\n"
        "To: основное машинное время, когда станок непосредственно обрабатывает деталь.\n"
        "Tv: вспомогательное время на установку, снятие, измерение, подвод и отвод инструмента.\n"
        "Tpz: подготовительно заключительное время на наладку, подготовку инструмента и запуск партии.\n"
        "Тшт: штучное время одной детали, обычно To + Tv без распределения Tpz.\n\n"
        "ИТОГО ПО ВРЕМЕНИ:\n"
        f"Суммарное Тшт по операциям: {total_t_sht:.2f} мин.\n"
        f"Суммарное Tpz: {total_tpz:.2f} мин.\n"
        f"Общее время с Tpz: {total_time:.2f} мин ({total_time / 60:.2f} ч).\n"
        f"Ставка труда: {labor_rate:.2f} руб/час.\n"
        f"Итоговая трудовая себестоимость по Тшт: {total_cost:.2f} руб."
    )


def _tcp_normalize_requisites(value: str | None, placeholder: str) -> str:
    v = (value or "").strip()
    return v if v else placeholder


def _tcp_normalize_header_key(s: str) -> str:
    return (
        (s or "")
        .replace("ё", "е")
        .replace("Ё", "Е")
        .strip()
    )


def _tcp_extract_part_name(content: str) -> str:
    work = _tcp_normalize_header_key(content)
    m = re.search(r"НАИМЕНОВАНИЕ\s*:\s*(.+)", work, re.IGNORECASE)
    if m:
        return m.group(1).strip()[:300]
    return ""


_TCP_HEADER_ALIASES: dict[str, tuple[str, ...]] = {
    "НАИМЕНОВАНИЕ": ("НАИМЕНОВАНИЕ",),
    "ТПКО": ("ТПКО",),
    "ЗАГОТОВКА": ("ЗАГОТОВКА",),
    "ДИАМЕТРЫ И РАЗМЕРЫ": ("ДИАМЕТРЫ И РАЗМЕРЫ", "ДИАМЕТРЫ", "РАЗМЕРЫ"),
    "ДОПУСКИ ФОРМЫ": ("ДОПУСКИ ФОРМЫ", "ДОПУСКИ ФОРМЫ (ДФР)", "ДФР"),
    "ИНСТРУМЕНТ ПО ОПЕРАЦИЯМ": ("ИНСТРУМЕНТ ПО ОПЕРАЦИЯМ", "ИНСТРУМЕНТ"),
    "РЕЖИМЫ РЕЗАНИЯ": ("РЕЖИМЫ РЕЗАНИЯ", "РЕЖИМЫ ОБРАБОТКИ"),
    "НОРМИРОВАНИЕ ВРЕМЕНИ": ("НОРМИРОВАНИЕ ВРЕМЕНИ", "НОРМИРОВАНИЕ", "НОРМЫ ВРЕМЕНИ"),
    "ПОСЛЕДОВАТЕЛЬНОСТЬ ОПЕРАЦИЙ": ("ПОСЛЕДОВАТЕЛЬНОСТЬ ОПЕРАЦИЙ", "ПОСЛЕДОВАТЕЛЬНОСТЬ"),
    "ЭКОНОМИЧЕСКИЙ РАСЧЕТ": (
        "ЭКОНОМИЧЕСКИЙ РАСЧЕТ",
        "ЭКОНОМИЧЕСКИЙ РАСЧЁТ",
        "ЭКОНОМИЧЕСКИЙ РАСЧЕТ И СЕБЕСТОИМОСТЬ",
        "ЭКОНОМИКА",
    ),
    "ТЕХНИЧЕСКИЙ АНАЛИЗ": ("ТЕХНИЧЕСКИЙ АНАЛИЗ",),
    "РЕКОМЕНДАЦИИ ПО ИЗГОТОВЛЕНИЮ": ("РЕКОМЕНДАЦИИ ПО ИЗГОТОВЛЕНИЮ", "РЕКОМЕНДАЦИИ"),
    "РАСШИФРОВКА СТАНДАРТОВ": ("РАСШИФРОВКА СТАНДАРТОВ", "РАСШИФРОВКА СТАНДАРТОВ (ГОСТ/ОСТ)"),
}


def _tcp_all_boundary_names() -> tuple[str, ...]:
    names: list[str] = []
    for tpl in _TCP_HEADER_ALIASES.values():
        names.extend(tpl)
    # уникальные, длинные первыми чтобы не матчить короткие преждевременно
    uniq = sorted(set(names), key=lambda x: (-len(x), x))
    return tuple(uniq)


def _tcp_header_regex_fragment() -> str:
    parts: list[str] = []
    for name in _tcp_all_boundary_names():
        esc = re.escape(_tcp_normalize_header_key(name))
        parts.append(esc)
    return "(?:" + "|".join(parts) + ")"


def _tcp_extract_block(content: str, header_key: str, max_len: int = 4000) -> str:
    """Текст после заголовка раздела до следующего известного заголовка."""
    work = _tcp_normalize_header_key(content)
    aliases = _TCP_HEADER_ALIASES.get(header_key, (header_key,))
    found = None
    for alias in aliases:
        esc = re.escape(_tcp_normalize_header_key(alias))
        m = re.search(rf"(?im)(?:^|\n)\s*{esc}\s*:?\s*", work)
        if m:
            found = m
            break
    if not found:
        return ""
    start = found.end()
    rest = work[start:]
    stop = len(rest)
    boundary = re.compile(
        rf"(?im)(?:^|\n)\s*{_tcp_header_regex_fragment()}\s*:?",
        re.MULTILINE,
    )
    m2 = boundary.search(rest)
    if m2:
        stop = m2.start()
    text = rest[:stop].strip()
    return text[:max_len] if text else ""


def _tcp_normalize_compare(s: str) -> str:
    return " ".join((s or "").lower().split())


def _tcp_compact_section(text: str, max_lines: int = 20, max_chars: int = 1200) -> str:
    """Ужимает текст раздела: без пустых строк, без дословных повторов строк, с лимитами."""
    seen: set[str] = set()
    lines: list[str] = []
    for raw in text.splitlines():
        line = raw.strip()
        if len(line) < 2:
            continue
        key = _tcp_normalize_compare(line)
        if key in seen:
            continue
        seen.add(key)
        lines.append(line)
        if len(lines) >= max_lines:
            break
    out = "\n".join(lines)
    if len(out) > max_chars:
        out = out[: max_chars - 1].rstrip() + "…"
    return out


def _tcp_run_style(
    run,
    bold: bool = False,
    size_pt: int = 11,
    italic: bool = False,
    *,
    preserve_font: bool = False,
) -> None:
    from docx.shared import Pt

    if not preserve_font:
        run.font.name = "Arial"
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic


def _tcp_apply_table_grid(table) -> None:
    try:
        table.style = "Table Grid"
    except KeyError:
        pass


def _tcp_cell_write(
    cell,
    text: str,
    *,
    bold: bool = False,
    size_pt: int = 11,
    preserve_font: bool = False,
) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    cell.text = ""
    p = cell.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    r = p.add_run(str(text))
    _tcp_run_style(r, bold=bold, size_pt=size_pt, preserve_font=preserve_font)


def _tcp_add_paragraph_styled(doc, text: str, bold: bool = False, size_pt: int = 11) -> None:
    p = doc.add_paragraph()
    r = p.add_run(text)
    _tcp_run_style(r, bold=bold, size_pt=size_pt)


def _tcp_section_title(doc, title: str) -> None:
    doc.add_paragraph()
    p = doc.add_paragraph()
    r = p.add_run(title)
    _tcp_run_style(r, bold=True, size_pt=12)


def _tcp_center_line(doc, text: str, *, bold: bool = True, size_pt: int = 14) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(text)
    _tcp_run_style(r, bold=bold, size_pt=size_pt)


def _tcp_add_letterhead_placeholders(doc) -> None:
    """Блок под фирменный бланк: пользователь подставляет свою шапку или заполняет строки."""
    _tcp_section_title(doc, "Бланк организации (вставьте фирменную шапку или заполните)")
    _tcp_add_paragraph_styled(
        doc,
        "Организация-исполнитель: _________________________________________________________________",
        bold=False,
    )
    _tcp_add_paragraph_styled(
        doc,
        "Адрес, тел., e-mail: ______________________________________________________________________",
        bold=False,
    )
    _tcp_add_paragraph_styled(
        doc,
        "ИНН / КПП / ОГРН (при необходимости): _______________________________________________________",
        bold=False,
    )
    doc.add_paragraph()


def _tcp_first_line(text: str, max_len: int = 200) -> str:
    for line in (text or "").splitlines():
        s = line.strip()
        if len(s) >= 2:
            return s[:max_len]
    return ""


def _tcp_subject_fields(content: str, part: str, drawing_filename: str) -> dict[str, str]:
    name = (part or "").strip() or "—"
    stem = Path(drawing_filename).stem if (drawing_filename or "").strip() else ""
    designation = stem if stem else "—"
    if designation == "—":
        m = re.search(
            r"(?:обозначени[ея]|децимальн\w+\s+номер|черт[её]ж\s*№)[:\s]+([A-ZА-ЯЁ0-9.\-–—()]+)",
            content,
            re.IGNORECASE,
        )
        if m:
            designation = m.group(1).strip()
    qty = "1"
    mq = re.search(
        r"(?:партия|тираж|количество\s+в\s+заказе|заказ)[\s:]*(\d+)\s*(?:шт)?",
        content,
        re.IGNORECASE,
    )
    if mq:
        qty = mq.group(1)
    mass = "—"
    for pat in (
        r"масса\s+готов\w*\s+детали[^0-9]*(\d+[.,]?\d*)\s*(?:кг|г)?",
        r"масса\s+детали[^0-9]*(\d+[.,]?\d*)\s*(?:кг|г)?",
        r"масса\s+заготовки[^0-9]*(\d+[.,]?\d*)\s*(?:кг|г)?",
        r"масса[^:\n]{0,24}[:\s]+(\d+[.,]?\d*)\s*(?:кг|г)?",
        r"[Mm]\s*=\s*(\d+[.,]?\d*)\s*(?:кг|г)?",
        r"вес[^:\n]{0,24}[:\s]+(\d+[.,]?\d*)\s*(?:кг|г)?",
    ):
        mm = re.search(pat, content, re.IGNORECASE)
        if mm:
            val_str = mm.group(1).replace(",", ".")
            try:
                val_flt = float(val_str)
                matched_snippet = mm.group(0).lower()
                if (" г" in matched_snippet or matched_snippet.endswith("г") or "грамм" in matched_snippet) and "кг" not in matched_snippet:
                    val_flt /= 1000.0
                    mass = f"{val_flt:.6f}".rstrip("0").rstrip(".").replace(".", ",") + " кг"
                else:
                    # Используем точное значение из чертежа без округления
                    clean_str = val_str.rstrip("0").rstrip(".") if "." in val_str else val_str
                    mass = f"{clean_str.replace('.', ',')} кг"
            except ValueError:
                mass = f"{val_str} кг"
            break
    tpko = _tcp_first_line(_tcp_extract_block(content, "ТПКО", 800))
    zag = _tcp_first_line(_tcp_extract_block(content, "ЗАГОТОВКА", 800))
    material = tpko or zag or "—"
    if material == "—":
        m = re.search(r"материал[:\s]+([^\n]{3,160})", content, re.IGNORECASE)
        if m:
            material = m.group(1).strip()
    if material == "—":
        m = re.search(
            r"марка\s+стали[:\s]+([A-ZА-ЯЁ0-9.\-–—\s]{2,40})",
            content,
            re.IGNORECASE,
        )
        if m:
            material = f"Марка стали: {m.group(1).strip()}"
    return {
        "name": name,
        "designation": designation,
        "qty": qty,
        "material": material,
        "mass": mass,
    }


def _tcp_to_float(s: str) -> float | None:
    if s is None:
        return None
    try:
        return float(str(s).replace(" ", "").replace(",", "."))
    except ValueError:
        return None


def _tcp_format_money_rub(amount: float | None) -> str:
    if amount is None:
        return "—"
    rounded = round(float(amount), 2)
    sign = "-" if rounded < 0 else ""
    rounded = abs(rounded)
    integer = int(rounded)
    frac = int(round((rounded - integer) * 100))
    if frac >= 100:
        integer += 1
        frac = 0
    int_str = f"{integer:,}".replace(",", " ")
    return f"{sign}{int_str},{frac:02d}"


def _tcp_format_qty(v: float) -> str:
    if abs(v - round(v)) < 0.01:
        return str(int(round(v)))
    return str(v).replace(".", ",")


def _tcp_format_decimal_comma(v: float, decimals: int | None = None) -> str:
    """Форматирование числа с запятой. Без decimals сохраняет точные значащие цифры без округления."""
    if decimals is not None:
        return f"{float(v):.{decimals}f}".replace(".", ",")
    s = f"{float(v):.6f}".rstrip("0").rstrip(".")
    if not s:
        s = "0"
    return s.replace(".", ",")


def _tcp_parse_rub_in_text(text: str) -> float | None:
    if not text:
        return None
    amounts: list[float] = []
    for m in re.finditer(
        r"(\d[\d\s]*(?:[.,]\d+)?)\s*(?:руб\.?|₽|р\.?\s*/\s*(?:кг|час))",
        text,
        re.IGNORECASE,
    ):
        v = _tcp_to_float(m.group(1))
        if v is not None:
            amounts.append(v)
    if not amounts:
        m = re.search(r"=\s*(\d[\d\s]*(?:[.,]\d+)?)\s*$", text.strip())
        if m:
            return _tcp_to_float(m.group(1))
        m = re.search(r"(\d[\d\s]*(?:[.,]\d+)?)\s*$", text.strip())
        if m:
            return _tcp_to_float(m.group(1))
    return max(amounts) if amounts else None


def _tcp_find_econ_line(econ: str, *keywords: str) -> str:
    for line in (econ or "").splitlines():
        low = line.lower()
        if any(k.lower() in low for k in keywords):
            if any(c.isdigit() for c in line):
                return line.strip()
    return ""


def _tcp_steel_grade_from_material(material: str) -> str:
    m = (material or "").strip()
    if not m or m == "—":
        return ""
    m = re.sub(r"марка\s+стали\s*:\s*", "", m, flags=re.IGNORECASE).strip()
    if len(m) <= 30:
        return m
    return ""


def _tcp_format_material_cell(material: str) -> str:
    s = _tcp_scrub_gost_cell(material)
    if s == "—":
        return s
    if re.search(r"марка\s+стали", s, re.IGNORECASE):
        return s[:200]
    grade = _tcp_steel_grade_from_material(s)
    if grade and len(grade) <= 24 and re.match(r"^[A-ZА-ЯЁ0-9\s\-–—]+$", grade, re.I):
        return f"Марка стали: {grade}"
    return s[:200]


def _tcp_parse_material_row(text: str) -> tuple[str, float | None]:
    m = re.search(
        r"(\d+[.,]?\d*)\s*кг\s*[×xх*]\s*(\d+[.,]?\d*)\s*руб",
        text,
        re.IGNORECASE,
    )
    if m:
        raw_kg = m.group(1).replace(".", ",")
        kg, price = _tcp_to_float(m.group(1)), _tcp_to_float(m.group(2))
        if kg is not None and price is not None:
            total = kg * price
            calc = f"{raw_kg} кг × {_tcp_format_money_rub(price)} руб/кг"
            return calc, total
    line = _tcp_find_econ_line(text, "материал", "заготовк")
    if line:
        amt = _tcp_parse_rub_in_text(line)
        if amt is not None:
            calc = line.split(":", 1)[-1].strip()[:120] if ":" in line else line[:120]
            return calc, amt
    return "По данным технического отчёта", None


def _tcp_parse_labor_row(text: str) -> tuple[str, float | None]:
    t_min = None
    rate = None
    m_time = re.search(r"(\d+[.,]?\d*)\s*мин", text, re.I)
    if m_time:
        t_min = _tcp_to_float(m_time.group(1))
    m_rate = re.search(r"(\d+[.,]?\d*)\s*руб\s*/\s*час", text, re.I)
    if m_rate:
        rate = _tcp_to_float(m_rate.group(1))
    line = _tcp_find_econ_line(text, "труд", "фот", "зарплат", "оплат")
    if line:
        if t_min is None:
            m_time = re.search(r"(\d+[.,]?\d*)\s*мин", line, re.I)
            if m_time:
                t_min = _tcp_to_float(m_time.group(1))
        if rate is None:
            m_rate = re.search(r"(\d+[.,]?\d*)\s*руб\s*/\s*час", line, re.I)
            if m_rate:
                rate = _tcp_to_float(m_rate.group(1))
        if t_min is None or rate is None:
            amt = _tcp_parse_rub_in_text(line)
            if amt is not None:
                calc = (
                    line.split(":", 1)[-1].strip()[:120]
                    if ":" in line
                    else "По нормированию времени отчёта"
                )
                return calc, amt
    if t_min is not None and rate is not None:
        total = (t_min / 60) * rate
        t_disp = _tcp_format_decimal_comma(t_min)
        calc = f"({t_disp} мин / 60) × {_tcp_format_money_rub(rate)} руб/час"
        return calc, total
    return "По нормированию времени отчёта", None


def _tcp_parse_generic_row(
    text: str, keywords: tuple[str, ...], default_calc: str
) -> tuple[str, float | None]:
    line = _tcp_find_econ_line(text, *keywords)
    if line:
        amt = _tcp_parse_rub_in_text(line)
        if amt is not None:
            calc = line.split(":", 1)[-1].strip()[:120] if ":" in line else default_calc
            if len(calc) > 120:
                calc = default_calc
            return calc, amt
    return default_calc, None


def _tcp_build_commercial_table_rows(content: str, subj: dict) -> list[list[str]]:
    """Таблица §2 по образцу tkp (14).docx: статья | расчёт | сумма."""
    econ = _tcp_strip_gost_mentions(_tcp_extract_block(content, "ЭКОНОМИЧЕСКИЙ РАСЧЕТ", 20000))
    scan = (econ + "\n" + (content or ""))[:25000]
    grade = _tcp_steel_grade_from_material(subj.get("material", ""))
    mat_title = f"Материал ({grade})" if grade else "Материал"

    mat_calc, mat_sum = _tcp_parse_material_row(scan)
    labor_calc, labor_sum = _tcp_parse_labor_row(scan)
    tool_calc, tool_sum = _tcp_parse_generic_row(
        scan, ("инструмент", "расходник"), "Фикс. затраты по тех. отчету"
    )
    overhead_calc, overhead_sum = _tcp_parse_generic_row(
        scan, ("накладн", "цехов"), "Цеховые затраты"
    )

    parts = [x for x in (mat_sum, labor_sum, tool_sum, overhead_sum) if x is not None]
    full_calc, full_sum = _tcp_parse_generic_row(
        scan,
        ("полная себестоимость", "итоговая себестоимость", "производственн"),
        "Сумма производственных затрат",
    )
    if full_sum is None and parts:
        full_sum = sum(parts)
        full_calc = "Сумма производственных затрат"

    profit_calc, profit_sum = _tcp_parse_generic_row(
        scan, ("прибыл", "рентабельн"), "Рентабельность"
    )
    if profit_sum is None and full_sum is not None:
        pct = 20.0
        pct_line = _tcp_find_econ_line(scan, "прибыл", "рентаб")
        if pct_line:
            m_pct = re.search(r"(\d+[.,]?\d*)\s*%", pct_line)
            if m_pct:
                pct = _tcp_to_float(m_pct.group(1)) or 20.0
        profit_sum = full_sum * (pct / 100)
        profit_calc = f"Рентабельность ({pct:.0f}%)"

    total_calc, total_sum = _tcp_parse_generic_row(
        scan,
        ("итоговая цена", "итого", "цена изделия", "стоимость изделия"),
        "Без учета НДС",
    )
    if total_sum is None and full_sum is not None and profit_sum is not None:
        total_sum = full_sum + profit_sum

    def row(article: str, calc: str, amount: float | None) -> list[str]:
        return [article, calc, _tcp_format_money_rub(amount)]

    return [
        row(mat_title, mat_calc, mat_sum),
        row("Затраты на труд (Тшт)", labor_calc, labor_sum),
        row("Инструмент и расходники", tool_calc, tool_sum),
        row("Накладные расходы", overhead_calc, overhead_sum),
        row("ПОЛНАЯ СЕБЕСТОИМОСТЬ", full_calc, full_sum),
        row("Норма прибыли (20%)", profit_calc, profit_sum),
        row("ИТОГОВАЯ ЦЕНА", total_calc, total_sum),
    ]


def _tcp_extract_delivery_paragraph(content: str, part: str, designation: str) -> str:
    work = content or ""
    for pat in (
        r"(?:для\s+детали[^.]{10,500}\.)",
        r"(?:срок\s+поставки[^.]{20,500}\.)",
    ):
        m = re.search(pat, work, re.IGNORECASE | re.DOTALL)
        if m:
            para = re.sub(r"\s+", " ", m.group(0).strip())
            cleaned = _tcp_strip_gost_mentions(para)
            if cleaned:
                return cleaned[:900]
    nm = (part or "").strip() or "изделие"
    des = (designation or "").strip()
    if des and des != "—":
        return (
            f"Для детали «{nm}» ({des}) срок поставки уточняется по согласованию "
            "с учётом технологического цикла из отчёта."
        )
    return (
        f"Для изделия «{nm}» срок поставки уточняется по согласованию "
        "с учётом технологического цикла из отчёта."
    )


def _tcp_add_data_table(doc, headers: list[str], rows: list[list[str]]) -> None:
    ncols = len(headers)
    table = doc.add_table(rows=1 + len(rows), cols=ncols)
    _tcp_apply_table_grid(table)
    for j, h in enumerate(headers):
        _tcp_cell_write(table.rows[0].cells[j], h, bold=True, size_pt=11)
    for i, row_vals in enumerate(rows, start=1):
        for j in range(ncols):
            val = row_vals[j] if j < len(row_vals) else ""
            _tcp_cell_write(table.rows[i].cells[j], val, bold=False)


def _tcp_resolve_template_path() -> Path:
    """Шаблон ТКП в репозитории: api_backend_source/templates/tkp_template.docx."""
    here = Path(__file__).resolve().parent
    template = here / "templates" / "tkp_template.docx"
    if template.is_file():
        return template
    raise FileNotFoundError(
        "Не найден шаблон ТКП: api_backend_source/templates/tkp_template.docx. "
        "Склонируйте репозиторий полностью или выполните: "
        "git add -f api_backend_source/templates/tkp_template.docx"
    )


def _tcp_iter_body_blocks(doc):
    from docx.oxml.text.paragraph import CT_P
    from docx.oxml.table import CT_Tbl
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    for child in doc.element.body.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, doc)
        elif isinstance(child, CT_Tbl):
            yield Table(child, doc)


def _tcp_clear_paragraph_content(paragraph) -> None:
    from docx.oxml.ns import qn

    el = paragraph._element
    p_pr = el.find(qn("w:pPr"))
    for child in list(el):
        if child is not p_pr:
            el.remove(child)


def _tcp_write_simple_para(
    paragraph,
    text: str,
    *,
    bold: bool = False,
    size_pt: float = 11,
    align=None,
    italic: bool = False,
    preserve_font: bool = False,
) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH

    _tcp_clear_paragraph_content(paragraph)
    if align is not None:
        paragraph.alignment = align
    run = paragraph.add_run(str(text))
    _tcp_run_style(
        run, bold=bold, size_pt=size_pt, italic=italic, preserve_font=preserve_font
    )


def _tcp_write_party_intro_paragraph(paragraph, qty: str, *, preserve_font: bool = False) -> None:
    _tcp_clear_paragraph_content(paragraph)
    r1 = paragraph.add_run("Расчет стоимости произведен для партии в ")
    _tcp_run_style(r1, size_pt=9.5, preserve_font=preserve_font)
    r2 = paragraph.add_run(f"{qty} шт.")
    _tcp_run_style(r2, bold=True, size_pt=9.5, preserve_font=preserve_font)
    r3 = paragraph.add_run(
        " на основании технического анализа КД и производственных нормативов"
    )
    _tcp_run_style(r3, size_pt=9.5, preserve_font=preserve_font)


def _tcp_fill_table_data(table, rows: list[list[str]], *, preserve_font: bool = False) -> None:
    for ri, vals in enumerate(rows):
        if ri >= len(table.rows):
            break
        for ci, val in enumerate(vals):
            if ci >= len(table.rows[ri].cells):
                break
            cell = table.rows[ri].cells[ci]
            is_header = ri == 0
            if preserve_font and cell.paragraphs and cell.paragraphs[0].runs:
                is_header = bool(cell.paragraphs[0].runs[0].bold)
            _tcp_cell_write(
                cell,
                val,
                bold=is_header,
                size_pt=11,
                preserve_font=preserve_font,
            )


def _tcp_find_para_index(para_blocks, predicate) -> int | None:
    for i, paragraph in enumerate(para_blocks):
        if predicate((paragraph.text or "").strip()):
            return i
    return None


def _tcp_set_inline_image(paragraph, image, *, width_cm: float = 14) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.shared import Cm

    _tcp_clear_paragraph_content(paragraph)
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    buf = io.BytesIO()
    image.save(buf, format="PNG")
    buf.seek(0)
    paragraph.add_run().add_picture(buf, width=Cm(width_cm))


def _tcp_build_appendix_b_rows(
    content: str,
    commercial_rows: list[list[str]],
    subj: dict[str, str],
) -> list[list[str]]:
    """Приложение Б как в образце: 3 параметра + заголовок."""
    grade = _tcp_steel_grade_from_material(subj.get("material", ""))
    weight = "—"
    mat_price = "—"
    labor_rate = "—"
    for crow in commercial_rows or []:
        if len(crow) < 2:
            continue
        art, calc = (crow[0] or "").lower(), crow[1] or ""
        if "материал" in art:
            m = re.search(r"(\d+[.,]?\d*)\s*кг", calc, re.I)
            if m:
                weight = f"{m.group(1).replace('.', ',')} кг"
            elif subj.get("mass") and subj.get("mass") != "—":
                weight = subj.get("mass")
            m2 = re.search(r"(\d[\d\s]*[.,]\d+)\s*руб\s*/\s*кг", calc, re.I)
            if m2:
                mat_price = f"{m2.group(1).strip()} руб/кг"
        if "труд" in art:
            m3 = re.search(r"(\d[\d\s]*[.,]\d+)\s*руб\s*/\s*час", calc, re.I)
            if m3:
                labor_rate = f"{m3.group(1).strip()} руб/час"
    scan = content or ""
    if weight == "—":
        m = re.search(r"(\d+[.,]?\d*)\s*кг", scan, re.I)
        if m:
            weight = f"{m.group(1).replace('.', ',')} кг (допущение)"
    if mat_price == "—":
        m = re.search(r"(\d[\d\s]*[.,]\d+)\s*руб\s*/\s*кг", scan, re.I)
        if m:
            mat_price = f"{m.group(1).strip()} руб/кг (допущение)"
    if labor_rate == "—":
        m = re.search(r"(\d[\d\s]*[.,]\d+)\s*руб\s*/\s*час", scan, re.I)
        if m:
            labor_rate = f"{m.group(1).strip()} руб/час"
    if weight != "—" and "(допущение)" not in weight and "(по расчёту)" not in weight:
        weight = f"{weight} (допущение)" if weight.endswith("кг") else weight
    if mat_price != "—" and "(допущение)" not in mat_price:
        mat_price = f"{mat_price} (допущение)"
    mat_label = f"Цена материала {grade}" if grade else "Цена материала"
    return [
        ["Параметр / статья", "Значение"],
        ["Вес заготовки", weight],
        [mat_label, mat_price],
        ["Ставка труда", labor_rate],
    ]


def _tcp_fill_document_from_template(
    doc,
    *,
    content: str,
    subj: dict[str, str],
    part: str,
    df: str,
    no: str,
    od: str,
    rec: str,
    commercial_rows: list[list[str]],
    delivery: str,
    image=None,
    supplier_line: str | None = None,
) -> None:
    from docx.enum.text import WD_ALIGN_PARAGRAPH
    from docx.table import Table
    from docx.text.paragraph import Paragraph

    if df:
        subtitle = f"по конструкторской документации «{df}»"
    elif subj["name"] != "—":
        subtitle = f"на изготовление: «{subj['name']}»"
    else:
        subtitle = "по конструкторской документации заказчика"

    spec_headers = [
        "Наименование",
        "Обозначение",
        "Кол-во, шт.",
        "Материал",
        "Масса детали, кг",
    ]
    mat_cell = _tcp_format_material_cell(subj["material"])
    spec_table_rows = [
        spec_headers,
        [subj["name"], subj["designation"], subj["qty"], mat_cell, subj["mass"]],
    ]
    commercial_headers = ["Статья затрат", "Значение / Расчет", "Сумма, руб."]
    commercial_table_rows = [commercial_headers] + list(commercial_rows)
    appendix_rows = _tcp_build_appendix_b_rows(content, commercial_rows, subj)

    blocks = list(_tcp_iter_body_blocks(doc))
    para_blocks: list[Paragraph] = []
    table_blocks: list[Table] = []
    for block in blocks:
        if isinstance(block, Paragraph):
            para_blocks.append(block)
        elif isinstance(block, Table):
            table_blocks.append(block)

    if len(para_blocks) < 22 or len(table_blocks) < 3:
        raise ValueError("Шаблон ТКП имеет неожиданную структуру")

    preserve_font = True

    def pb(i: int) -> Paragraph:
        return para_blocks[i]

    caption_i = _tcp_find_para_index(
        para_blocks, lambda t: t.startswith("Рисунок —")
    )
    footer_i = _tcp_find_para_index(
        para_blocks, lambda t: "Мгновенная смета" in t or "Smart Engineering" in t or "справочные" in t
    )
    if caption_i is None:
        caption_i = min(19, len(para_blocks) - 4)
    if footer_i is None:
        footer_i = len(para_blocks) - 1
    image_i = caption_i + 1
    if image_i >= footer_i:
        image_i = max(caption_i + 1, footer_i - 1)

    _tcp_write_simple_para(
        pb(0),
        f"Исх. № {no} от «{od}»",
        size_pt=9,
        align=WD_ALIGN_PARAGRAPH.RIGHT,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(1),
        "ТЕХНИКО-КОММЕРЧЕСКОЕ ПРЕДЛОЖЕНИЕ",
        bold=True,
        size_pt=15,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(2), subtitle, size_pt=11, align=WD_ALIGN_PARAGRAPH.CENTER, preserve_font=preserve_font
    )
    _tcp_write_simple_para(
        pb(3), f"Уважаемый(ая) {rec}!", size_pt=11, preserve_font=preserve_font
    )
    propose = "Предлагаем изготовление и поставку по сводным данным ниже."
    if supplier_line and supplier_line.strip():
        propose = supplier_line.strip() + "\n" + propose
    _tcp_write_simple_para(pb(4), propose, size_pt=11, preserve_font=preserve_font)
    _tcp_write_simple_para(
        pb(5), "1. Предмет предложения", bold=True, size_pt=12, preserve_font=preserve_font
    )
    _tcp_fill_table_data(table_blocks[0], spec_table_rows, preserve_font=preserve_font)
    _tcp_write_simple_para(
        pb(6), "2. Коммерческие условия и расчёт", bold=True, size_pt=12, preserve_font=preserve_font
    )
    _tcp_write_party_intro_paragraph(pb(7), subj["qty"], preserve_font=preserve_font)
    _tcp_fill_table_data(table_blocks[1], commercial_table_rows, preserve_font=preserve_font)
    _tcp_write_simple_para(pb(8), delivery, size_pt=11, preserve_font=preserve_font)
    _tcp_write_simple_para(
        pb(9),
        "Условия оплаты и поставки — в договоре. Документ не является публичной офертой.",
        size_pt=11,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(10), "3. Подписи", bold=True, size_pt=12, preserve_font=preserve_font
    )
    _tcp_write_simple_para(
        pb(11),
        "Исполнитель: _________________________ / _________________ /  М.П.",
        size_pt=11,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(12),
        "Заказчик:  _________________________ / _________________ /",
        size_pt=11,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(13),
        "Тел., e-mail: _____________________________________________",
        size_pt=11,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(14),
        "ПРИЛОЖЕНИЯ",
        bold=True,
        size_pt=14,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(15),
        "Приложение А. Спецификация (сводно)",
        bold=True,
        size_pt=12,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(16),
        "Таблица спецификации приведена в разделе 1 настоящего предложения (дублирование не приводится).",
        size_pt=11,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(17),
        "Приложение Б. Калькуляция (по данным отчёта)",
        bold=True,
        size_pt=12,
        preserve_font=preserve_font,
    )
    _tcp_fill_table_data(table_blocks[2], appendix_rows, preserve_font=preserve_font)
    _tcp_write_simple_para(
        pb(18),
        "Приложение В. Эскиз / фрагмент конструкторской документации",
        bold=True,
        size_pt=12,
        preserve_font=preserve_font,
    )
    _tcp_write_simple_para(
        pb(caption_i),
        "Рисунок — фрагмент КД (по загрузке пользователя)",
        size_pt=9,
        italic=True,
        align=WD_ALIGN_PARAGRAPH.CENTER,
        preserve_font=preserve_font,
    )
    if image:
        try:
            _tcp_set_inline_image(pb(image_i), image)
        except Exception:
            _tcp_write_simple_para(
                pb(image_i),
                "Не удалось вставить изображение.",
                size_pt=11,
                preserve_font=preserve_font,
            )
    else:
        _tcp_clear_paragraph_content(pb(image_i))
    for i in range(image_i + 1, footer_i):
        _tcp_clear_paragraph_content(para_blocks[i])
    _tcp_write_simple_para(
        pb(footer_i),
        "Данные по КД — справочные, перепроверка технологом. Не публичная оферта. "
        "Подготовлено средствами «Мгновенная смета».",
        size_pt=9,
        italic=True,
        preserve_font=preserve_font,
    )


def save_to_tcp(
    content: str,
    out_path: str,
    *,
    image=None,
    recipient_name: str = "",
    outgoing_number: str = "",
    outgoing_date: str = "",
    drawing_filename: str = "",
    supplier_line: str | None = None,
    commercial_rows: list[list[str]] | None = None,
) -> str:
    """ТКП в DOCX: заполнение шаблона docs/tkp (14).docx данными анализа ИИ."""
    from docx import Document

    content = _tcp_strip_emojis(content or "")

    part = _tcp_extract_part_name(content)
    df = (drawing_filename or "").strip()
    subj = _tcp_subject_fields(content, part, df)
    if df:
        stem = Path(df).stem
        if stem:
            subj["designation"] = stem
        subj["name"] = "—"

    no = _tcp_normalize_requisites(outgoing_number, "_____")
    od = _tcp_normalize_requisites(outgoing_date, datetime.now().strftime("%d.%m.%Y"))
    rec = _tcp_normalize_requisites(recipient_name, "______________________")

    if commercial_rows:
        table_rows = commercial_rows
    else:
        table_rows = _tcp_build_commercial_table_rows(content, subj)
    delivery = _tcp_extract_delivery_paragraph(content, part or "изделие", subj["designation"])

    template_path = _tcp_resolve_template_path()
    doc = Document(str(template_path))
    _tcp_fill_document_from_template(
        doc,
        content=content,
        subj=subj,
        part=part,
        df=df,
        no=no,
        od=od,
        rec=rec,
        commercial_rows=table_rows,
        delivery=delivery,
        image=image,
        supplier_line=supplier_line,
    )
    doc.save(out_path)
    return out_path


def extract_pdf_drawing_meta(pdf_bytes: bytes) -> dict[str, Any]:
    """Извлекает из текстового слоя PDF чертежа точные данные основной надписи (ГОСТ 2.104):
    массу детали (графа 5), обозначение (графа 2), наименование (графа 1), материал (графа 3), масштаб (графа 6).
    Корректно декодирует кодировки Windows-1251 / CP1251 без искажений.
    """
    try:
        import fitz  # PyMuPDF
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        if doc.page_count < 1:
            return {}
        page = doc[0]
        blocks = page.get_text("blocks")
        decoded_blocks = []
        for b in blocks:
            raw_txt = b[4].strip()
            if not raw_txt:
                continue
            txt = raw_txt
            try:
                txt = raw_txt.encode("latin1").decode("cp1251")
            except Exception:
                pass
            decoded_blocks.append((b[0], b[1], b[2], b[3], txt))

        stamp_hdr = None
        for b in decoded_blocks:
            if "масса" in b[4].lower() and "масштаб" in b[4].lower():
                stamp_hdr = b
                break

        mass_val = None
        scale_val = None
        if stamp_hdr:
            candidates = []
            for b in decoded_blocks:
                if b == stamp_hdr:
                    continue
                if (stamp_hdr[1] - 10 <= b[1] <= stamp_hdr[3] + 65) and (stamp_hdr[0] - 30 <= b[0] <= stamp_hdr[2] + 30):
                    for line in b[4].splitlines():
                        t = line.strip()
                        if re.match(r"^\d+[.,]\d+$", t):
                            candidates.append((b, t))
                        elif ":" in t:
                            scale_val = t
            if candidates:
                mass_val = candidates[0][1]

        full_text = "\n".join(b[4] for b in decoded_blocks)
        if not mass_val:
            m = re.search(r"(?:масса|вес|mass)[:\s]+(\d+[.,]?\d*)", full_text, re.I)
            if m:
                mass_val = m.group(1)

        des_m = re.search(r"\b([А-ЯA-Z]{3,5}\.\d{5,8}[\d.\-]+)\b", full_text)
        designation = des_m.group(1) if des_m else None

        mat_val = None
        for b in decoded_blocks:
            t = b[4]
            t_low = t.lower()
            if any(k in t_low for k in ["пруток", "лист ", "круг", "поковка", "д16", "д16т", "ад33", "ад31", "в95", "амг", "амц", "09г2с", "12х18н10т", "сталь 45", "сталь 40х", "40х", "30хгса", "лс59", "браж", "вт1-0", "гост 21488", "гост 4784"]):
                if not t_low.startswith("листов") and "докум" not in t_low:
                    mat_val = t.replace("\n", " ").strip()
                    break

        part_name = None
        for b in decoded_blocks:
            t = b[4].strip()
            if any(h in t.lower() for h in ["копировал", "разраб", "пров", "утв", "формат"]):
                continue
            for known in ["Корпус", "Крышка", "Пластина", "Фланец", "Втулка", "Вал", "Штуцер", "Кронштейн", "Плита", "Кольцо", "Опора", "Секция"]:
                if re.search(rf"\b{re.escape(known)}\b", t, re.IGNORECASE):
                    part_name = known
                    break
            if part_name:
                break

        return {
            "mass_kg": mass_val,
            "designation": designation,
            "material": mat_val,
            "part_name": part_name,
            "scale": scale_val,
        }
    except Exception as e:
        return {}
