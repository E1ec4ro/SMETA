"""Тесты слияния цен на сырье из экономических параметров и устранения заглушки 628 руб."""

import json
import sys
from pathlib import Path

_api_src = Path(__file__).resolve().parents[2] / "api_backend_source"
if str(_api_src) not in sys.path:
    sys.path.insert(0, str(_api_src))

from web_server import _extract_material_lines_from_economics, _merge_enterprise_settings_from_json


def test_extract_material_lines_from_economics() -> None:
    econ_bundle = {
        "v": 3,
        "tables": {
            "materials": {
                "form4": {
                    "section1": [
                        {"name": "Сталь 45", "unit": "кг", "consumption": "1.5", "price": "450", "vat": "без НДС"},
                        {"name": "", "price": ""},
                    ],
                    "section2": [],
                },
                "form5": [],
                "form6": [],
            }
        },
    }
    raw_json = json.dumps(econ_bundle)
    lines, first_price = _extract_material_lines_from_economics(raw_json)
    assert len(lines) == 1
    assert "Сталь 45: 450.00 руб/кг" in lines[0]
    assert first_price == 450.0


def test_merge_enterprise_settings_prioritizes_user_steel_price() -> None:
    econ_bundle = {
        "v": 3,
        "tables": {
            "materials": {
                "form4": {
                    "section1": [
                        {"name": "Сталь 45", "unit": "кг", "consumption": "1.0", "price": "450", "vat": "без НДС"}
                    ]
                }
            }
        },
    }
    client_settings = {
        "default_material_price_per_kg": "628",
        "material_prices_text": "Сталь ХВГ: 628 руб/кг\nПрокат Ø170: 72 руб/кг",
    }
    settings = _merge_enterprise_settings_from_json(
        json.dumps(client_settings),
        economics_params=json.dumps(econ_bundle),
    )
    # Пользовательская цена 450 руб должна быть в ценах материалов
    assert "450.00 руб/кг" in settings.material_prices_text
    # Заглушка 628 руб должна быть удалена
    assert "628" not in settings.material_prices_text
    assert settings.default_material_price_per_kg == 450.0

    prompt = settings.prompt_block()
    assert "450.00 руб/кг" in prompt
    assert "628" not in prompt
