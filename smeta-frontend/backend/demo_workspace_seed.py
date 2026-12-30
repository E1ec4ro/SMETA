"""Демонстрационные параметры предприятия для учётной записи demo (чертёж БПАГ.313319.15.50.401 «Корпус»)."""

from __future__ import annotations

from typing import Any

# Согласовано с frontend/static/demo_korpus_workspace.js → enterprise
DEMO_ENTERPRISE: dict[str, Any] = {
    "employee_fot_per_month": "98500",
    "working_hours_per_month": "168",
    "labor_cost_per_hour": "586",
    "default_material_price_per_kg": "180",
    "tool_cost_per_part": "465",
    "consumables_cost_per_part": "88",
    "overhead_percent": "132",
    "batch_size": "20",
    "material_prices_text": (
        "Сталь 45 ГОСТ 1050-2013: 180 руб/кг\n"
        "Сталь 40Х ГОСТ 4543-2016: 220 руб/кг\n"
        "Прокат круглый конструкционный ГОСТ 2590 (заготовка Ø170 мм): 72 руб/кг\n"
        "Резцы твердосплавные фасочные (комплект на партию 20 шт. — 18500 руб, т.е. 925 руб/дет.): 925 руб/дет\n"
        "СОЖ универсальная (расход на партию 20 шт. — 4200 руб, т.е. 210 руб/дет.): 210 руб/дет"
    ),
    "tool_database_text": (
        '{"ops_table": [["1", "Черновое точение фланца", "Токарный 16К20", "0,22", "820", '
        '"Токарь 6 разряда", "340", "3,2 н/ч"], ["2", "Чистовая расточка", "Токарный с ЧПУ", '
        '"0,38", "1350", "Токарь-универсал", "395", "4,6 н/ч"], ["3", "Контроль ОТК", "КИМ", '
        '"0,06", "610", "Контролёр", "295", "0,55 н/ч"], ["4", "Финиш притирание", "Притир", '
        '"0,15", "0", "Слесарь", "410", "2,0 н/ч"]]}'
    ),
}

EMPTY_ECONOMICS_BUNDLE: dict[str, Any] = {
    "v": 3,
    "mode": "file_manual",
    "fileLabel": None,
    "mainFields": [],
    "hasVat": False,
    "cycle": [],
    "tables": {
        "norms": {
            "salary_main": "100000.00",
            "add_salary": "8",
            "insurance": "30",
            "accident": "0.2",
            "overhead_prod": "100",
            "overhead_admin": "100",
            "overhead_mgmt": "100",
            "transport": "5",
            "commercial": "5",
            "profit_ext": "0",
            "profit_own": "20",
        },
        "materials": {
            "form4": {"section1": [], "section2": []},
            "form5": [],
            "form6": [],
        },
        "labor": {"salary": [], "form7": []},
        "services": [],
    },
    "planned_calc": {
        "product_name": "",
        "calc_unit": "",
        "tech_docs": "",
        "totals": {},
    },
}
