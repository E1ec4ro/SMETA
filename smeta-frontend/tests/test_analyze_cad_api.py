from pathlib import Path

from fastapi.testclient import TestClient

from backend.main import app, current_user
from backend.models import UserContext
from backend.services.dwg_analyzer import DWGAnalyzer


def test_analyze_cad_contract(monkeypatch) -> None:
    def _fake_user() -> UserContext:
        return UserContext(
            user_id=1,
            company_id=1,
            company="DEMO",
            login="demo",
            display_name="Demo",
            daily_limit_override=-1,
            is_admin=False,
        )

    def _fake_analyze(self, file_path: Path) -> dict:
        return {
            "metadata": {"file_name": file_path.name, "units": "Millimeters", "version": "AC1032"},
            "title_block": {"part_name": "Тестовая деталь", "material": "ХВГ", "gost_material": "ГОСТ 5950-2000"},
            "technical_requirements": {"hardness": "HRC 55..59", "note": "Тест"},
            "stock": {"type": "Сортовой прокат", "diameter_mm": 100, "gost": "ГОСТ 2590-2006"},
            "dimensions_and_tolerances": [{"feature": "⌀100 h12"}],
            "geometric_tolerances": [{"symbol": "◎", "description": "соосность"}],
            "tools_by_operation": {"черновое точение": "VB1308F"},
            "cutting_data": {"черновое точение": {"vc": 120}},
            "time_standards": [{"operation": "010", "Тшт": 10}],
            "textual_description": "1. НАИМЕНОВАНИЕ\nТестовая деталь",
        }

    app.dependency_overrides[current_user] = _fake_user
    monkeypatch.setattr(DWGAnalyzer, "analyze", _fake_analyze)
    try:
        client = TestClient(app)
        resp = client.post(
            "/api/analyze-cad",
            files={"cad_file": ("sample.dxf", b"0\nSECTION\n2\nHEADER\n0\nENDSEC\n0\nEOF\n", "application/dxf")},
        )
        assert resp.status_code == 200
        payload = resp.json()
        assert payload["ok"] is True
        assert "analysis_data" in payload
        assert payload["report_text"] == payload["textual_description"]
        assert payload["analysis_data"]["title_block"]["part_name"] == "Тестовая деталь"
    finally:
        app.dependency_overrides.pop(current_user, None)
