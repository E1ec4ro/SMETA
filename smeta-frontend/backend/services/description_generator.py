"""
Человекочитаемое описание результата парсинга DWG/DXF.
Формат сознательно приближен к стилю основного ИИ-отчёта (изображение + ТК): развернутые формулировки по ТПКО, заготовке, размерам и ДФР.
"""

from __future__ import annotations

import re
from typing import Any


def _fmt_value(value: Any, fallback: str = "Не найдено") -> str:
    if value is None:
        return fallback
    if isinstance(value, str):
        return value.strip() or fallback
    return str(value)


def _is_placeholder(value: Any) -> bool:
    """Пустые и неизвлечённые поля — не выводим в текст отчёта."""
    if value is None:
        return True
    s = str(value).strip()
    if not s:
        return True
    low = s.lower().replace("ё", "е")
    if low in ("не найдено", "не определено", "n/a", "na", "-", "—"):
        return True
    if s == "Не найдено":
        return True
    return False


def _display_str(value: Any) -> str:
    """Строка для вывода; пустое значение не должно попадать в отчёт без проверки _is_placeholder."""
    if value is None:
        return ""
    if isinstance(value, str):
        return value.strip()
    return str(value).strip()


def _num_ru(value: Any) -> str:
    if value is None:
        return ""
    try:
        v = float(value)
        if abs(v - round(v)) < 1e-9:
            return str(int(round(v)))
        s = f"{v:.6f}".rstrip("0").rstrip(".")
        if not s:
            s = "0"
        return s.replace(".", ",")
    except (TypeError, ValueError):
        return str(value).replace(".", ",")


def _normalize_gost_token(s: str) -> str:
    return re.sub(r"\s+", " ", (s or "").strip().upper().replace("ГОСТ", "ГОСТ"))


def _standards_lookup(standards: list[dict[str, Any]]) -> dict[str, str]:
    out: dict[str, str] = {}
    for row in standards:
        if not isinstance(row, dict):
            continue
        key = _normalize_gost_token(str(row.get("standard") or ""))
        desc = _fmt_value(row.get("description"), "")
        if key and desc and desc != "Не найдено":
            out[key] = desc
    return out


def _find_standard_description(standards_map: dict[str, str], *candidates: str) -> str:
    for c in candidates:
        cc = _normalize_gost_token(c)
        if not cc:
            continue
        if cc in standards_map:
            return standards_map[cc]
        for k, v in standards_map.items():
            if cc in k or k in cc:
                return v
    return ""


# Короткие пояснения к частым ГОСТам сортамента/материала (если в чертеже нет своей расшифровки).
_GOST_HINTS: tuple[tuple[str, str], ...] = (
    ("2590", "Прокат стальной горячекатаный круглый."),
    ("5950", "Прутки, полосы и мотки из инструментальной легированной стали."),
    ("4543", "Легированные качественные стали."),
    ("380", "Сталь углеродистая обыкновенного качества."),
    ("5632", "Нержавеющие стали и сплавы коррозионностойкие, жаростойкие и жаропрочные."),
)


def _gost_with_hint(code: str, standards_map: dict[str, str]) -> str:
    base = _fmt_value(code, "").strip()
    if not base or base == "Не найдено":
        return "Не найдено."
    extra = _find_standard_description(standards_map, base)
    if not extra:
        digits = re.sub(r"\D", "", base)
        for prefix, hint in _GOST_HINTS:
            if prefix in digits or digits.startswith(prefix):
                extra = hint
                break
    if extra and extra not in base:
        return f"{base} {extra}".strip()
    return base


_GOST_308_BOILER = (
    "Единая система конструкторской документации (ЕСКД). Указание допусков формы и расположения поверхностей."
)


def _gost_308_prefix(gost: str) -> str:
    g = _fmt_value(gost, "").strip()
    if not g or g == "Не найдено":
        return _GOST_308_BOILER
    compact = g.replace(" ", "")
    if "2.308" in compact:
        return f"{g}. {_GOST_308_BOILER}"
    return f"{g}."


def _fit_system_comment(fit: str | None) -> str:
    if not fit:
        return ""
    f = str(fit).strip()
    if not f:
        return ""
    fu = f.upper()
    if fu.startswith("H") or fu.startswith("Б"):
        return "Посадка в системе отверстия."
    if fu[0].islower():
        return "Посадка в системе вала."
    return "Посадка по обозначению на чертеже."


def _deviation_narrative(lo: Any, hi: Any) -> str:
    if lo is None and hi is None:
        return ""
    try:
        a = float(lo) if lo is not None else None
        b = float(hi) if hi is not None else None
    except (TypeError, ValueError):
        return ""
    if a is not None and b is not None:
        if a <= 0 <= b or (a < b and a < 0 < b):
            return f"Допуск плюс {_num_ru(b)} до минус {_num_ru(abs(a))} мм."
        if a >= 0 and b >= 0:
            return f"Допуск плюс {_num_ru(a)} до плюс {_num_ru(b)} мм."
        if a <= 0 and b <= 0:
            return f"Допуск минус {_num_ru(abs(a))} до минус {_num_ru(abs(b))} мм."
        return f"Предельные отклонения: нижнее {_num_ru(a)} мм, верхнее {_num_ru(b)} мм."
    if a is not None:
        if abs(a) < 1e-12:
            return ""
        if a > 0:
            return f"Допуск плюс {_num_ru(a)} мм."
        if a < 0:
            return f"Допуск минус {_num_ru(abs(a))} мм."
        return f"Допуск {_num_ru(a)} мм."
    if b is not None:
        if abs(b) < 1e-12:
            return ""
        if b > 0:
            return f"Допуск плюс {_num_ru(b)} мм."
        if b < 0:
            return f"Допуск минус {_num_ru(abs(b))} мм."
        return f"Допуск {_num_ru(b)} мм."
    return ""


def _dimension_line(row: dict[str, Any]) -> str:
    th = row.get("thread")
    feat = str(row.get("feature") or "").strip()
    if th:
        body = feat if feat else str(th)
        return (
            f"{body}: резьбовая группа по обозначению {th}. "
            f"Число перед «отв.» — количество отверстий; диаметр резьбы задаётся обозначением M…, не как отдельный линейный номинал детали."
        )

    nom = row.get("nominal")
    fit = row.get("fit")
    lo = row.get("deviation_lower")
    hi = row.get("deviation_upper")
    fit_title = (
        fit
        if isinstance(fit, str) and fit.strip() and re.match(r"^[A-Za-zА-Яа-яёЁ]\d{1,2}$", fit.strip())
        else None
    )
    if nom is not None:
        title = f"Размер {_num_ru(nom)}" + (f" {fit_title}" if fit_title else "")
    elif feat and feat != "Не найдено":
        title = feat if feat.lower().startswith("размер") else f"Размер по чертежу: {feat}"
    else:
        title = "Размер"

    clauses: list[str] = []
    dev = _deviation_narrative(lo, hi)
    if dev:
        clauses.append(dev)
    it = row.get("it")
    if it is not None:
        clauses.append(f"Квалитет IT{it}.")
    fc = _fit_system_comment(fit if isinstance(fit, str) else None)
    if fc:
        clauses.append(fc)

    low_feat = feat.lower()
    if row.get("joint_bracket"):
        clauses.append(
            "Размер дан в квадратных скобках на чертеже — по ЕСКД совместная обработка с парной деталью (см. ТТ п. 7)."
        )
    if row.get("reference_dimension"):
        clauses.append(
            "По ЕСКД размер в круглых скобках на чертеже обычно трактуется как справочный ориентир; контроль по нему уточняют по полному комплекту документации."
        )
    if not dev and not it and not fit:
        if "справочн" in low_feat or "reference" in low_feat:
            clauses.append("Справочный размер без допуска.")
        elif not clauses and feat and feat != "Не найдено":
            clauses.append("Параметры допуска по тексту размера на чертеже.")

    body = " ".join(clauses).strip()
    if body:
        return f"{title}: {body}"
    return ""


def _geo_line(g: dict[str, Any]) -> str:
    sym = _fmt_value(g.get("symbol"))
    descr = _fmt_value(g.get("description"), "")
    datum = _fmt_value(g.get("datum"))
    val = g.get("value")
    gost = str(g.get("gost") or "")
    feat = str(g.get("feature") or "").strip()

    intro = _gost_308_prefix(gost)
    val_phrase = ""
    if val is not None:
        try:
            vf = float(val)
            val_phrase = f"Значение допуска {_num_ru(vf)} мм"
        except (TypeError, ValueError):
            val_phrase = f"Значение допуска {val}"
    else:
        val_phrase = "Значение допуска по чертежу"

    sym_label = sym
    if sym == "[FCF]":
        sym_label = "рамка ДФР (поле DXF TOLERANCE)"

    if descr and descr != "Не найдено":
        kind = descr.rstrip(".")
        middle = f"{val_phrase} ({kind})"
    else:
        middle = val_phrase

    base_phrase = "относительно базы не указана на чертеже."
    if datum and datum != "Не найдено":
        base_phrase = f"относительно базы {datum}."

    head = sym_label if sym == "[FCF]" else f"Символ {sym_label}"
    base = f"{head}: {intro} {middle}; {base_phrase}"
    if feat and sym not in feat and len(feat) < 220:
        base += f" Фрагмент надписи на чертеже: «{feat}»."
    return base.strip()


def _stock_lines(stock: dict[str, Any], std_map: dict[str, str]) -> list[str]:
    """Только извлечённые данные; без заглушек «не определён»."""
    lines: list[str] = []
    t_raw = _display_str(stock.get("type"))
    unknown = not t_raw or t_raw.lower() in ("не найдено", "не определено")
    d = stock.get("diameter_mm")
    if not unknown:
        low = t_raw.lower()
        if d and "прокат" in low and "круг" not in low:
            lines.append(f"Тип: {t_raw} круглого сечения; диаметр заготовки по данным чертежа: {_num_ru(d)} мм.")
        elif d:
            lines.append(f"Тип: {t_raw}; диаметр {_num_ru(d)} мм.")
        else:
            lines.append(f"Тип: {t_raw}.")
    elif d is not None:
        lines.append(f"Диаметр заготовки по данным чертежа: {_num_ru(d)} мм.")

    sg = _display_str(stock.get("gost"))
    if sg and not _is_placeholder(sg):
        gh = _gost_with_hint(sg, std_map)
        if gh and "Не найдено" not in gh:
            lines.append(f"ГОСТ сортамента: {gh}")

    mp = stock.get("mass_part_kg")
    ms = stock.get("mass_stock_kg")
    kim = stock.get("kim") or 0.75
    if mp:
        lines.append(f"Масса готовой детали: {_num_ru(mp)} кг.")
    if ms:
        lines.append(f"Масса заготовки: {_num_ru(ms)} кг (с учётом КИМ = {_num_ru(kim)}).")
    elif mp:
        calc_ms = mp / kim
        lines.append(f"Масса заготовки: {_num_ru(calc_ms)} кг (с учётом КИМ = {_num_ru(kim)}).")

    ap = stock.get("cutting_depth_ap_mm")
    allowance = stock.get("total_allowance_mm")
    passes = stock.get("estimated_passes")
    s_th = stock.get("sheet_thickness_mm")
    if allowance and allowance > 0:
        lines.append(f"Общий припуск на механическую обработку (Delta): {_num_ru(allowance)} мм.")
        lines.append(f"Рекомендуемая глубина среза за рабочий проход (ap): {_num_ru(ap or 2.5)} мм.")
        lines.append(f"Расчетное количество рабочих проходов (i): {passes} (снятие припуска {_num_ru(allowance)} мм).")
        lines.append(f"Влияние на машинное время: время обработки пропорционально числу проходов To = {passes} * L / (n * f).")
    elif s_th:
        lines.append(f"Глубина среза (толщина разрезаемого листа S): {_num_ru(s_th)} мм.")
        if stock.get("laser_speed_m_min"):
            lines.append(f"Скорость лазерной резки V: {_num_ru(stock['laser_speed_m_min'])} м/мин, время врезки: {_num_ru(stock.get('pierce_time_sec', 0.5))} с.")

    return lines


def generate_description(analysis_data: dict[str, Any]) -> str:
    title = analysis_data.get("title_block") or {}
    tech_req = analysis_data.get("technical_requirements") or {}
    stock = analysis_data.get("stock") or {}
    dims = analysis_data.get("dimensions_and_tolerances") or []
    geo = analysis_data.get("geometric_tolerances") or []
    surf = analysis_data.get("surface_finish") or []
    standards = analysis_data.get("standards_explanation") or []
    tables = analysis_data.get("tables") or []
    quality = analysis_data.get("quality") or {}

    std_map = _standards_lookup(standards if isinstance(standards, list) else [])

    sections: list[tuple[str, list[str]]] = []

    name_lines: list[str] = []
    pn = title.get("part_name")
    if not _is_placeholder(pn):
        name_lines.append(_display_str(pn))
    if name_lines:
        sections.append(("НАИМЕНОВАНИЕ", name_lines))

    tpko: list[str] = []
    mat = title.get("material")
    if not _is_placeholder(mat):
        tpko.append(f"Марка стали: {_display_str(mat)}")
    g_mat = _display_str(title.get("gost_material"))
    if not _is_placeholder(g_mat):
        mat_expl = _find_standard_description(std_map, g_mat, title.get("material") or "")
        if mat_expl and mat_expl not in g_mat:
            tpko.append(f"Стандарт: {g_mat} {mat_expl}".strip())
        else:
            hinted = _gost_with_hint(g_mat, std_map)
            if hinted and "Не найдено" not in hinted:
                tpko.append(f"Стандарт: {hinted}")
    note_tr = tech_req.get("note")
    if not _is_placeholder(note_tr):
        tpko.append(f"Свойства: {_display_str(note_tr)}")
    drn = str(tech_req.get("detail_radius_notes") or "").strip()
    if drn and not _is_placeholder(drn):
        tpko.append(f"Радиусы по видам (выноски, не пункты ТТ): {drn}")
    hd = tech_req.get("hardness")
    if not _is_placeholder(hd):
        tpko.append(f"Твердость: {_display_str(hd)}")
    if tpko:
        sections.append(("ТПКО", tpko))

    stock_body = _stock_lines(stock, std_map)
    if stock_body:
        sections.append(("ЗАГОТОВКА", stock_body))

    dim_lines: list[str] = []
    if dims:
        placeholder_only = all(
            isinstance(r, dict) and str(r.get("feature") or "").strip() == "Не найдено" for r in dims
        )
        if not placeholder_only:
            for row in dims:
                if not isinstance(row, dict):
                    continue
                if str(row.get("feature") or "").strip() == "Не найдено":
                    continue
                line = _dimension_line(row)
                if line:
                    dim_lines.append(line)
    if dim_lines:
        sections.append(("ДИАМЕТРЫ И РАЗМЕРЫ", dim_lines))

    surf_mean = [s for s in surf if isinstance(s, dict) and str(s.get("note") or "").strip()]
    surf_lines = [_display_str(sf.get("note")) for sf in surf_mean if _display_str(sf.get("note"))]
    if surf_lines:
        sections.append(("ШЕРОХОВАТОСТЬ И ТРЕБОВАНИЯ К ПОВЕРХНОСТИ", surf_lines))

    geo_lines: list[str] = []
    if geo:
        placeholder_only = all(
            isinstance(g, dict) and str(g.get("symbol") or "").strip() == "Не найдено" for g in geo
        )
        if not placeholder_only:
            for g in geo:
                if not isinstance(g, dict):
                    continue
                if str(g.get("symbol") or "").strip() == "Не найдено":
                    continue
                geo_lines.append(_geo_line(g))
    if geo_lines:
        sections.append(("ДОПУСКИ ФОРМЫ (ДФР)", geo_lines))

    dims_n = len([r for r in dims if isinstance(r, dict) and r.get("feature") != "Не найдено"])
    geo_n = len([g for g in geo if isinstance(g, dict) and g.get("symbol") != "Не найдено"])
    surf_n = len(surf_mean)

    if dims_n or geo_n or surf_n:
        dim_prim = quality.get("dimensions_count") if isinstance(quality, dict) else None
        tol_ent = quality.get("tolerance_entities_count") if isinstance(quality, dict) else None
        tab_acad = quality.get("acad_tables_count") if isinstance(quality, dict) else None
        extra_counts = ""
        if dim_prim is not None:
            extra_counts += f" Примитивов DIMENSION в файле: {dim_prim}."
        if tol_ent is not None and int(tol_ent or 0) > 0:
            extra_counts += f" Сущностей TOLERANCE (поля допусков DXF): {tol_ent}."
        if tab_acad is not None and int(tab_acad or 0) > 0:
            extra_counts += f" Таблиц ACAD_TABLE с разобранными ячейками: {tab_acad}."
        ta_parts = [
            "Деталь разобрана по данным DWG: извлечены текстовые надписи, атрибуты блоков и размерные пометки "
            "(включая подстановку измерения в текст размера и таблицы ACAD_TABLE при наличии)."
            f"{extra_counts}",
            f"Условных размерных строк после свёртки: {dims_n}; элементов ДФР: {geo_n}; пометок шероховатости: {surf_n}.",
        ]
        if not _is_placeholder(tech_req.get("hardness")):
            ta_parts.append(f"Твердость по ТТ: {_display_str(tech_req.get('hardness'))}.")
        sections.append(("ТЕХНИЧЕСКИЙ АНАЛИЗ", ta_parts))

    std_lines: list[str] = []
    if isinstance(standards, list):
        for s in standards:
            if not isinstance(s, dict):
                continue
            std = _display_str(s.get("standard"))
            desc = _display_str(s.get("description"))
            if _is_placeholder(std) or _is_placeholder(desc):
                continue
            std_lines.append(f"- {std}: {desc}")
    if std_lines:
        sections.append(("РАСШИФРОВКА СТАНДАРТОВ", std_lines))

    table_lines: list[str] = []
    if tables:
        for table in tables[:5]:
            if not isinstance(table, dict):
                continue
            name = _display_str(table.get("name")) or "таблица"
            src = _display_str(table.get("source"))
            lay = table.get("layout")
            lay_s = f", лист {_display_str(lay)}" if lay else ""
            rows = table.get("rows") if isinstance(table.get("rows"), list) else []
            preview = ""
            if rows:
                chunks: list[str] = []
                for row in rows[:12]:
                    if isinstance(row, list):
                        cells = [str(c).strip() for c in row if str(c).strip()]
                        if cells:
                            chunks.append(" | ".join(cells))
                    else:
                        sl = str(row).strip()
                        if sl:
                            chunks.append(sl)
                preview = "; ".join(chunks)[:900]
            line = f"- {name} ({src}{lay_s})"
            if preview:
                line += f": {preview}"
            table_lines.append(line)
    if table_lines:
        sections.append(("ФРАГМЕНТЫ ТАБЛИЦ И МНОГОСТРОЧНОГО ТЕКСТА DWG", table_lines))

    parts: list[str] = []
    for i, (heading, lines) in enumerate(sections, start=1):
        parts.append(f"{i}. {heading}:")
        parts.extend(lines)
        parts.append("")

    return "\n".join(parts).strip()
