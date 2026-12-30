from backend.services.description_generator import generate_description


def test_generate_description_contains_key_sections() -> None:
    data = {
        "title_block": {"part_name": "БПАГ.313319.15.50.401 Корпус", "material": "ХВГ", "gost_material": "ГОСТ 5950-2000"},
        "technical_requirements": {"hardness": "HRC 55..59", "note": "Закалить до твердости HRC 55..59"},
        "stock": {"type": "Сортовой прокат", "diameter_mm": 180, "gost": "ГОСТ 2590-2006"},
        "dimensions_and_tolerances": [{"feature": "⌀120 g6", "nominal": 120, "fit": "g6", "it": 6}],
        "surface_finish": [{"note": "Ra 1,6"}],
        "geometric_tolerances": [
            {"symbol": "◎", "description": "соосность", "datum": "Б", "value": 0.01, "gost": "ГОСТ 2.308"}
        ],
        "standards_explanation": [{"standard": "ГОСТ 5950-2000", "description": "Инструментальная сталь"}],
    }
    text = generate_description(data)
    assert text
    assert "НАИМЕНОВАНИЕ:" in text
    assert "ТПКО:" in text
    assert "Стандарт:" in text
    assert "Твердость:" in text
    assert "ШЕРОХОВАТОСТЬ" in text
    assert "Ra 1,6" in text
    assert "ДОПУСКИ ФОРМЫ (ДФР):" in text
    assert "Символ ◎:" in text
    assert "ГОСТ 2.308" in text
    assert "8. РЕКОМЕНДАЦИИ ПО ИЗГОТОВЛЕНИЮ" not in text
    assert "9. ИНСТРУМЕНТ (по операциям)" not in text
    assert "10. РЕЖИМЫ РЕЗАНИЯ" not in text
    assert "11. НОРМИРОВАНИЕ ВРЕМЕНИ" not in text
    assert "БПАГ.313319.15.50.401 Корпус" in text
    assert "Размер 120 g6" in text or "120 g6" in text
    assert "Не найдено" not in text


def test_dimension_narrative_with_deviations() -> None:
    data = {
        "title_block": {"part_name": "Тест", "material": "-", "gost_material": "-"},
        "technical_requirements": {},
        "stock": {},
        "dimensions_and_tolerances": [
            {"feature": "114,6", "nominal": 114.6, "fit": None, "it": 9, "deviation_lower": -0.04, "deviation_upper": 0.01}
        ],
        "geometric_tolerances": [],
        "standards_explanation": [],
    }
    text = generate_description(data)
    assert "114,6" in text or "114.6" in text
    assert "Квалитет IT9" in text
    assert "30893.2" not in text


def test_geo_empty_lists_emits_minimal_text_without_placeholders() -> None:
    data = {
        "title_block": {"part_name": "Тест", "material": "-", "gost_material": "-"},
        "technical_requirements": {},
        "stock": {},
        "dimensions_and_tolerances": [],
        "geometric_tolerances": [],
        "standards_explanation": [],
    }
    text = generate_description(data)
    assert "Тест" in text
    assert "Не найдено" not in text
    assert "30893.2" not in text
