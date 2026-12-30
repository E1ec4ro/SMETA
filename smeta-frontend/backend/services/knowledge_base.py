from __future__ import annotations

from typing import Any


MATERIAL_KB: dict[str, dict[str, Any]] = {
    "ХВГ": {
        "gost_material": "ГОСТ 5950-2000",
        "note": "Инструментальная легированная сталь повышенной износостойкости.",
        "hardness": "HRC 55..59",
        "tools_by_operation": {
            "черновое точение": "Пластина VB1308F (или аналог)",
            "чистовое точение": "VBMT160404 (или аналог)",
            "развертывание 4H7": "CoroReamer 835 (или аналог)",
        },
        "cutting_data": {
            "черновое точение": {"vc": 120, "f": 0.3, "ap": 2.5},
            "чистовое точение": {"vc": 180, "f": 0.1, "ap": 0.5},
        },
    },
    "40Х": {
        "gost_material": "ГОСТ 4543-2016",
        "note": "Конструкционная легированная сталь, часто используется под закалку и отпуск.",
        "hardness": "HRC 28..45",
        "tools_by_operation": {
            "черновое точение": "CNMG120408 (твердый сплав)",
            "чистовое точение": "VNMG160404 (твердый сплав)",
        },
        "cutting_data": {
            "черновое точение": {"vc": 170, "f": 0.28, "ap": 2.0},
            "чистовое точение": {"vc": 220, "f": 0.12, "ap": 0.6},
        },
    },
    "СТ3": {
        "gost_material": "ГОСТ 380-2005",
        "note": "Углеродистая сталь обыкновенного качества.",
        "hardness": "HB 120..170",
        "tools_by_operation": {
            "черновое точение": "TNMG160408",
            "чистовое точение": "VBMT160404",
        },
        "cutting_data": {
            "черновое точение": {"vc": 200, "f": 0.3, "ap": 2.5},
            "чистовое точение": {"vc": 260, "f": 0.12, "ap": 0.5},
        },
    },
    "12Х18Н10Т": {
        "gost_material": "ГОСТ 5632-2014",
        "note": "Коррозионностойкая аустенитная сталь.",
        "hardness": "HB 140..220",
        "tools_by_operation": {
            "черновое точение": "WNMG080408 (нерж. геометрия)",
            "чистовое точение": "VCGT160404 (нерж. геометрия)",
        },
        "cutting_data": {
            "черновое точение": {"vc": 110, "f": 0.22, "ap": 1.8},
            "чистовое точение": {"vc": 150, "f": 0.1, "ap": 0.4},
        },
    },
}


def _estimate_spindle_speed(vc: float, diameter_mm: float | None) -> int | None:
    if not diameter_mm or diameter_mm <= 0:
        return None
    # n = 1000*Vc / (pi*D)
    return int((1000.0 * float(vc)) / (3.1415926535 * float(diameter_mm)))


def enrich_semantic_report(data: dict[str, Any]) -> dict[str, Any]:
    title = data.get("title_block") or {}
    material = str(title.get("material") or "").upper().strip()
    kb = MATERIAL_KB.get(material) or {}
    stock = data.get("stock") or {}
    diameter = stock.get("diameter_mm")

    if kb:
        title.setdefault("gost_material", kb.get("gost_material") or "")

    tech_req = data.get("technical_requirements") or {}
    if kb:
        tech_req.setdefault("hardness", kb.get("hardness") or "")
        note_cur = str(tech_req.get("note") or "").strip()
        if not note_cur or note_cur == "Не найдено":
            kb_note = str(kb.get("note") or "").strip()
            if kb_note:
                tech_req["note"] = kb_note
    data["technical_requirements"] = tech_req

    tools = data.get("tools_by_operation") or {}
    if not tools and kb:
        tools = dict(kb.get("tools_by_operation") or {})
        if tools:
            tools["note"] = "Сгенерировано автоматически (подбор по базе знаний)."
    data["tools_by_operation"] = tools

    cutting = data.get("cutting_data") or {}
    if not cutting and kb:
        for op, params in (kb.get("cutting_data") or {}).items():
            row = dict(params)
            n = _estimate_spindle_speed(float(row.get("vc", 0) or 0), float(diameter or 0) if diameter else None)
            if n:
                row["n"] = n
            cutting[op] = row
        if cutting:
            cutting["note"] = "Сгенерировано автоматически (эвристики для материала)."
    data["cutting_data"] = cutting

    time_standards = data.get("time_standards") or []
    if not time_standards:
        time_standards = [
            {"operation": "005 Заготовительная / раскройная", "Тшт": 2.5, "note": "Допущение (раскрой на лазере или заготовительном участке)"},
            {"operation": "010 Токарная черновая", "Тшт": 16.0, "note": "Допущение (требуется уточнение)"},
            {"operation": "015 Токарная чистовая", "Тшт": 10.0, "note": "Допущение (требуется уточнение)"},
            {"operation": "020 Фрезерная с ЧПУ", "Тшт": 12.0, "note": "Допущение (механическое фрезерование плоскостей/пазов)"},
        ]
    data["time_standards"] = time_standards

    standards = data.get("standards_explanation") or []
    if not standards and title.get("gost_material"):
        standards.append(
            {
                "standard": str(title.get("gost_material")),
                "description": "Материал детали согласно обозначению в чертеже или базе знаний.",
            }
        )
    data["standards_explanation"] = standards
    data["title_block"] = title
    return data
