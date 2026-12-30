import json
import tempfile
import uuid
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.main import app, current_user
from backend.models import UserContext
from backend.storage import (
    compute_combined_hash,
    compute_drawing_file_hash,
    compute_params_hash,
    find_first_version_for_drawing,
    find_matching_drawing_analysis,
    add_drawing_version,
    save_drawing_analysis,
    get_drawing_history_record,
    init_storage_db,
    _connect,
)


@pytest.fixture(autouse=True)
def clean_test_db():
    init_storage_db()
    with _connect() as conn:
        conn.execute("DELETE FROM drawing_history WHERE demo_user_id IN (998, 999)")
    yield
    with _connect() as conn:
        conn.execute("DELETE FROM drawing_history WHERE demo_user_id IN (998, 999)")


def _mock_user() -> UserContext:
    return UserContext(
        user_id=999,
        company_id=1,
        company="TEST_ORG",
        login="test_engineer",
        display_name="Инженер Тест",
        daily_limit_override=-1,
        is_admin=False,
    )


def test_hashing_and_canonicalization() -> None:
    raw1 = b"%PDF-1.4 test drawing content A"
    raw2 = b"%PDF-1.4 test drawing content B"

    h1 = compute_drawing_file_hash(raw1)
    h2 = compute_drawing_file_hash(raw2)
    assert h1 != h2
    assert len(h1) == 64

    # Проверка нормализации параметров: одинаковый JSON в разном порядке ключей дает идентичный хэш
    p1 = compute_params_hash(
        enterprise_settings='{"hourly_rate": 1500, "vat": 20}',
        economics_params='{"batch_size": 50, "material_cost": 300}',
        tech_process="laser",
    )
    p2 = compute_params_hash(
        enterprise_settings='{"vat": 20, "hourly_rate": 1500}',
        economics_params='{"material_cost": 300, "batch_size": 50}',
        tech_process="LASER",
    )
    assert p1 == p2, "Параметры с разным порядком ключей должны нормализоваться в идентичный хэш"

    # Изменение экономического параметра дает другой хэш
    p3 = compute_params_hash(
        enterprise_settings='{"hourly_rate": 1500, "vat": 20}',
        economics_params='{"batch_size": 100, "material_cost": 300}',
        tech_process="laser",
    )
    assert p1 != p3, "Изменение размера партии должно приводить к изменению хэша параметров"

    # Изменение параметров предприятия дает другой хэш
    p4 = compute_params_hash(
        enterprise_settings='{"hourly_rate": 2000, "vat": 20}',
        economics_params='{"batch_size": 50, "material_cost": 300}',
        tech_process="laser",
    )
    assert p1 != p4, "Изменение ставки нормо-часа должно приводить к изменению хэша параметров"


def test_storage_versioning_and_first_version_tracking() -> None:
    init_storage_db()
    user_id = 998
    login = "test_user_v"

    with tempfile.TemporaryDirectory() as td:
        file_path = Path(td) / "detail_part_01.pdf"
        file_bytes = b"PDF dummy content for versioning test"
        file_path.write_bytes(file_bytes)

        f_hash = compute_drawing_file_hash(file_bytes)
        p_hash1 = compute_params_hash(enterprise_settings='{"rate": 1000}', tech_process="turning")
        c_hash1 = compute_combined_hash(f_hash, p_hash1)

        # 1. До добавления записей - совпадений нет
        assert find_first_version_for_drawing(user_id, f_hash) is None
        assert find_matching_drawing_analysis(user_id, f_hash, p_hash1) is None

        # 2. Добавляем версию 1
        rec1 = add_drawing_version(
            str(file_path),
            user_id=user_id,
            login=login,
            comment="Первая версия",
            file_hash=f_hash,
            params_hash=p_hash1,
            combined_hash=c_hash1,
        )
        saved1 = save_drawing_analysis(
            rec1["id"],
            {"final_clean": "Анализ детали версия 1", "total_price": 4500.0},
            file_hash=f_hash,
            params_hash=p_hash1,
            combined_hash=c_hash1,
            first_version_id=rec1["id"],
            is_first_version=1,
        )

        assert saved1["version_number"] == 1
        assert saved1["is_first_version"] == 1
        assert saved1["first_version_id"] == rec1["id"]

        # Первая версия находится и сопоставляется
        first_v = find_first_version_for_drawing(user_id, f_hash)
        assert first_v is not None
        assert first_v["id"] == rec1["id"]

        match1 = find_matching_drawing_analysis(user_id, f_hash, p_hash1)
        assert match1 is not None
        assert match1["id"] == rec1["id"]

        # 3. Изменяем параметры экономики: ставка 2000
        p_hash2 = compute_params_hash(enterprise_settings='{"rate": 2000}', tech_process="turning")
        c_hash2 = compute_combined_hash(f_hash, p_hash2)

        # Для новых параметров совпадения нет!
        assert find_matching_drawing_analysis(user_id, f_hash, p_hash2) is None

        # Создаем версию 2 (опирающуюся на первую версию)
        rec2 = add_drawing_version(
            str(file_path),
            user_id=user_id,
            login=login,
            comment="Вторая версия (изменены ставки)",
            file_hash=f_hash,
            params_hash=p_hash2,
            combined_hash=c_hash2,
            first_version_id=rec1["id"],
            is_first_version=0,
        )
        saved2 = save_drawing_analysis(
            rec2["id"],
            {"final_clean": "Анализ детали версия 2", "total_price": 9000.0},
            file_hash=f_hash,
            params_hash=p_hash2,
            combined_hash=c_hash2,
            first_version_id=rec1["id"],
            is_first_version=0,
        )

        assert saved2["version_number"] == 2
        assert saved2["is_first_version"] == 0
        assert saved2["first_version_id"] == rec1["id"]

        # Первая версия для чертежа по-прежнему rec1!
        first_v_after = find_first_version_for_drawing(user_id, f_hash)
        assert first_v_after["id"] == rec1["id"]

        # Проверка поиска по обоим наборам параметров
        assert find_matching_drawing_analysis(user_id, f_hash, p_hash1)["id"] == rec1["id"]
        assert find_matching_drawing_analysis(user_id, f_hash, p_hash2)["id"] == rec2["id"]


def test_api_analyze_idempotency_and_recalculation(monkeypatch) -> None:
    app.dependency_overrides[current_user] = _mock_user
    backend_call_count = 0

    class DummyResponse:
        def __init__(self, data: dict):
            self._data = data
            self.status_code = 200

        def json(self):
            return self._data

        def raise_for_status(self):
            pass

    async def _mock_request_backend(method, path, **kwargs):
        nonlocal backend_call_count
        backend_call_count += 1
        data = kwargs.get("data") or {}
        ent_str = data.get("enterprise_settings") or "{}"
        rate = 1000
        try:
            rate = json.loads(ent_str).get("hourly_rate", 1000)
        except Exception:
            pass
        price = float(rate) * 5.0
        return DummyResponse({
            "ok": True,
            "needs_clarification": False,
            "final_clean": f"Отчёт анализа (ставка {rate})",
            "result_plain": f"Отчёт анализа (ставка {rate})",
            "tech": "Техпроцесс точения",
            "otk": "Контроль ОТК",
            "glossary": "Глоссарий",
            "economics": f"Себестоимость: {price} руб.",
            "calc": {"total_cost": price, "price_with_margin": price * 1.2},
            "enterprise_settings": {"hourly_rate": rate},
            "api_usage": {"summary_ru": "100 токенов"},
        })

    monkeypatch.setattr("backend.main._request_api_backend", _mock_request_backend)

    try:
        client = TestClient(app)
        drawing_bytes = f"%PDF-1.4 Unique test drawing {uuid.uuid4()}".encode("utf-8")
        file_tuple = ("part_sample.pdf", drawing_bytes, "application/pdf")

        # -------------------------------------------------------------
        # Вызов 1: Первый анализ чертежа со ставкой 1000 руб.
        # -------------------------------------------------------------
        resp1 = client.post(
            "/api/analyze",
            files={"file": file_tuple},
            data={"enterprise_settings": json.dumps({"hourly_rate": 1000})},
        )
        assert resp1.status_code == 200
        body1 = resp1.json()
        assert body1["ok"] is True
        assert body1["cached"] is False
        assert body1["calc"]["total_cost"] == 5000.0
        assert body1["version_number"] == 1
        assert backend_call_count == 1
        first_id = body1["first_version_id"]

        # -------------------------------------------------------------
        # Вызов 2: Повторный анализ ТОГО ЖЕ САМОГО чертежа без изменений
        # -------------------------------------------------------------
        resp2 = client.post(
            "/api/analyze",
            files={"file": file_tuple},
            data={"enterprise_settings": json.dumps({"hourly_rate": 1000})},
        )
        assert resp2.status_code == 200
        body2 = resp2.json()
        assert body2["ok"] is True
        # Опирается на первую версию выполненного анализа из базы!
        assert body2["cached"] is True
        assert body2["from_database"] is True
        assert body2["first_version_id"] == first_id
        # Цена СТРОГО совпадает с первой версией (ни на копейку не изменилась)
        assert body2["calc"]["total_cost"] == 5000.0
        # Внешний бэкенд НЕ вызывался повторно!
        assert backend_call_count == 1, "При повторном анализе без изменений бэкенд не должен вызываться!"

        # -------------------------------------------------------------
        # Вызов 3: Изменение сопутствующих данных (параметр предприятия: ставка 2000 руб.)
        # -------------------------------------------------------------
        resp3 = client.post(
            "/api/analyze",
            files={"file": file_tuple},
            data={"enterprise_settings": json.dumps({"hourly_rate": 2000})},
        )
        assert resp3.status_code == 200
        body3 = resp3.json()
        assert body3["ok"] is True
        # ПО определило, что параметры изменились, и выполнило анализ заново!
        assert backend_call_count == 2, "При изменении ставки бэкенд обязан выполнить анализ заново!"
        assert body3["cached"] is False
        assert body3["calc"]["total_cost"] == 10000.0
        assert body3["version_number"] == 2
        assert body3["first_version_id"] == first_id

        # -------------------------------------------------------------
        # Вызов 4: Повторный анализ с новыми параметрами (ставка 2000 руб.)
        # -------------------------------------------------------------
        resp4 = client.post(
            "/api/analyze",
            files={"file": file_tuple},
            data={"enterprise_settings": json.dumps({"hourly_rate": 2000})},
        )
        assert resp4.status_code == 200
        body4 = resp4.json()
        assert body4["ok"] is True
        assert body4["cached"] is True
        assert body4["from_database"] is True
        assert body4["calc"]["total_cost"] == 10000.0
        assert backend_call_count == 2

        # -------------------------------------------------------------
        # Вызов 5: Возврат к исходным параметрам (ставка 1000 руб.)
        # -------------------------------------------------------------
        resp5 = client.post(
            "/api/analyze",
            files={"file": file_tuple},
            data={"enterprise_settings": json.dumps({"hourly_rate": 1000})},
        )
        assert resp5.status_code == 200
        body5 = resp5.json()
        assert body5["ok"] is True
        # Снова возвращает результат первой версии из базы данных!
        assert body5["cached"] is True
        assert body5["from_database"] is True
        assert body5["calc"]["total_cost"] == 5000.0
        assert backend_call_count == 2

        # -------------------------------------------------------------
        # Вызов 6: Загрузка ДРУГОГО чертежа (изменились данные в чертеже)
        # -------------------------------------------------------------
        different_drawing = b"%PDF-1.4 Completely different drawing byte stream"
        resp6 = client.post(
            "/api/analyze",
            files={"file": ("another_detail.pdf", different_drawing, "application/pdf")},
            data={"enterprise_settings": json.dumps({"hourly_rate": 1000})},
        )
        assert resp6.status_code == 200
        body6 = resp6.json()
        assert body6["ok"] is True
        # ПО определило новый чертёж и выполнило анализ!
        assert backend_call_count == 3, "Для нового чертежа обязан выполниться свежий анализ!"
        assert body6["version_number"] == 1

    finally:
        app.dependency_overrides.pop(current_user, None)
