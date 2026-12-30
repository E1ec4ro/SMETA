"""
Строки бланка «Плановая калькуляция затрат» (колонка «Наименование статей» как в эталонном бланке).
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, Optional


@dataclass(frozen=True)
class PlannedCalcRowSpec:
    code: str
    """Код строки; пустая строка — служебная строка без номера в колонке 1."""
    col_a: str
    """Текст в колонке «№№ строк» (часто совпадает с кодом статьи)."""
    label: str
    """Наименование статьи калькуляции."""
    muted: bool
    """Строка «в том числе» — оформление как подзаголовок."""
    skip_value: bool
    """Нет числового значения в колонке «Всего»."""


def planned_calc_row_specs() -> List[PlannedCalcRowSpec]:
    """Порядок строк совпадает с демо-интерфейсом и эталонным бланком."""
    return [
        PlannedCalcRowSpec("1", "1", "Материальные затраты - всего:", False, False),
        PlannedCalcRowSpec("inc1", "", "в том числе:", True, True),
        PlannedCalcRowSpec("1.1", "1.1", "приобретение сырья, материалов и вспомогательных материалов", True, False),
        PlannedCalcRowSpec("1.2", "1.2", "приобретение полуфабрикатов", True, False),
        PlannedCalcRowSpec("1.3", "1.3", "возвратные отходы", True, False),
        PlannedCalcRowSpec("1.4", "1.4", "приобретение комплектующих изделий", True, False),
        PlannedCalcRowSpec("1.5", "1.5", "оплата работ и услуг сторонних организаций производственного характера", True, False),
        PlannedCalcRowSpec("1.6", "1.6", "транспортно-заготовительные затраты", True, False),
        PlannedCalcRowSpec("1.7", "1.7", "топливо на технологические цели¹", True, False),
        PlannedCalcRowSpec("1.8", "1.8", "энергия на технологические цели¹", True, False),
        PlannedCalcRowSpec("1.9", "1.9", "тара и упаковка", True, False),
        PlannedCalcRowSpec("1.10", "1.10", "затраты на изделия собственного производства", True, False),
        PlannedCalcRowSpec("2", "2", "Затраты на оплату труда - всего:", False, False),
        PlannedCalcRowSpec("inc2", "", "в том числе:", True, True),
        PlannedCalcRowSpec("2.1", "2.1", "основная заработная плата", True, False),
        PlannedCalcRowSpec("2.2", "2.2", "дополнительная заработная плата", True, False),
        PlannedCalcRowSpec("3", "3", "Страховые взносы на обязательное социальное страхование", False, False),
        PlannedCalcRowSpec("4", "4", "Затраты на подготовку и освоение производства - всего:", False, False),
        PlannedCalcRowSpec("inc4", "", "в том числе:", True, True),
        PlannedCalcRowSpec("4.1", "4.1", "пусковые затраты", True, False),
        PlannedCalcRowSpec("4.2", "4.2", "затраты на подготовку и освоение новых видов продукции", True, False),
        PlannedCalcRowSpec("5", "5", "Затраты на специальную технологическую оснастку", False, False),
        PlannedCalcRowSpec("6", "6", "Затраты на специальное оборудование для научных (экспериментальных) работ²", False, False),
        PlannedCalcRowSpec("7", "7", "Специальные затраты", False, False),
        PlannedCalcRowSpec("8", "8", "Общепроизводственные затраты", False, False),
        PlannedCalcRowSpec("9", "9", "Общехозяйственные затраты", False, False),
        PlannedCalcRowSpec("10", "10", "Затраты на командировки", False, False),
        PlannedCalcRowSpec("11", "11", "Прочие прямые затраты", False, False),
        PlannedCalcRowSpec(
            "12",
            "12",
            "Затраты по работам (услугам), выполняемым (оказываемым) сторонними организациями³",
            False,
            False,
        ),
        PlannedCalcRowSpec("13", "13", "Производственная себестоимость", False, False),
        PlannedCalcRowSpec("14", "14", "Коммерческие (внепроизводственные) затраты", False, False),
        PlannedCalcRowSpec("15", "15", "Проценты по кредитам⁴", False, False),
        PlannedCalcRowSpec("16", "16", "Административно-управленческие расходы⁵", False, False),
        PlannedCalcRowSpec("17", "17", "Себестоимость продукции:", False, False),
        PlannedCalcRowSpec("inc17", "", "в том числе:", True, True),
        PlannedCalcRowSpec("inc17a", "", "привнесенные затраты", True, False),
        PlannedCalcRowSpec("inc17b", "", "собственные затраты", True, False),
        PlannedCalcRowSpec("18", "18", "Прибыль", False, False),
        PlannedCalcRowSpec("19", "19", "Цена продукции (без НДС)", False, False),
        PlannedCalcRowSpec("20", "20", "НДС 22%", False, False),
        PlannedCalcRowSpec("21", "21", "Цена продукции (с НДС)", False, False),
    ]


def amount_codes() -> List[str]:
    return [s.code for s in planned_calc_row_specs() if not s.skip_value]
