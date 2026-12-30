"""Проверка границ марки стали при валидации основного ответа ИИ."""

import sys
from pathlib import Path

_api_src = Path(__file__).resolve().parents[2] / "api_backend_source"
if str(_api_src) not in sys.path:
    sys.path.insert(0, str(_api_src))

from pipeline import _steel_mark_mentioned


def test_steel_mark_20_not_inside_120() -> None:
    assert not _steel_mark_mentioned("Размер 120 мм допуск по чертежу", "20")


def test_steel_mark_20_explicit() -> None:
    assert _steel_mark_mentioned("Материал: сталь 20 по ГОСТ 1050", "20")


def test_steel_mark_20_not_prefix_of_alloy() -> None:
    assert not _steel_mark_mentioned("Сталь 20Х13 конструкционная", "20")


def test_steel_mark_khvg_word_boundary() -> None:
    assert _steel_mark_mentioned("Марка стали ХВГ по ГОСТ 5950", "ХВГ")
