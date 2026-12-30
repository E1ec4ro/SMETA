import json
import sqlite3
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent
STORAGE_DIR = PROJECT_ROOT / "storage"
DB_PATH = STORAGE_DIR / "backend_settings.sqlite3"
ENTERPRISE_SETTINGS_KEY = "enterprise_settings"


def _connect_db() -> sqlite3.Connection:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def _init_kv() -> None:
    with _connect_db() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_kv (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )


def load_enterprise_settings_dict() -> dict:
    _init_kv()
    with _connect_db() as conn:
        row = conn.execute(
            "SELECT value FROM app_kv WHERE key = ?",
            (ENTERPRISE_SETTINGS_KEY,),
        ).fetchone()
    if not row or not row[0]:
        return {}
    try:
        data = json.loads(row[0])
    except json.JSONDecodeError:
        return {}
    return data if isinstance(data, dict) else {}


def save_enterprise_settings_dict(data: dict) -> None:
    _init_kv()
    payload = json.dumps(data or {}, ensure_ascii=False)
    with _connect_db() as conn:
        conn.execute(
            """
            INSERT INTO app_kv (key, value) VALUES (?, ?)
            ON CONFLICT(key) DO UPDATE SET value = excluded.value
            """,
            (ENTERPRISE_SETTINGS_KEY, payload),
        )


GOST_MATERIAL_DATABASE = {
    "Конструкционные": {
        "Ст3": "ГОСТ 380-2005. Аналоги: Ст3сп, Ст3пс.",
        "20": "ГОСТ 1050-2013. Аналоги: 15, 25.",
        "45": "ГОСТ 1050-2013. Аналоги: 40, 50, 40Х.",
        "40Х": "ГОСТ 4543-2016. Аналоги: 40ХН, 38ХГН.",
    },
    "Инструментальные": {
        "У8А": "ГОСТ 1435-99. Аналоги: У7А, У9А.",
        "ХВГ": "ГОСТ 5950-2000. Аналоги: 9ХС, ХГС.",
        "Р6М5": "ГОСТ 19265-73. Аналоги: Р6М5К5, Р18.",
    },
    "Нержавеющие": {
        "12Х18Н10Т": "ГОСТ 5632-2014. Аналоги: 08Х18Н10Т, AISI 321.",
        "20Х13": "ГОСТ 5632-2014. Аналоги: 12Х13, 30Х13.",
        "08Х18Н10": "ГОСТ 5632-2014. Аналоги: AISI 304.",
    },
}


GLOSSARY_DB = {
    "Ra": "Шероховатость поверхности (среднее арифметическое отклонение профиля).",
    "Rz": "Шероховатость поверхности (высота неровностей профиля по десяти точкам).",
    "IT": "Квалитет (степень точности). Чем меньше число, тем выше точность.",
    "ES": "Верхнее отклонение отверстия (по ГОСТ 25346).",
    "ei": "Нижнее отклонение вала (по ГОСТ 25346).",
    "ТПКО": "Технико-производственные контрольные операции.",
    "ГОСТ 2.308": "ЕСКД. Обозначения допусков формы и расположения.",
    "ГОСТ 2.309": "ЕСКД. Обозначения шероховатости поверхностей.",
    "ГОСТ 2.307": "ЕСКД. Нанесение размеров и предельных отклонений.",
    "ГОСТ 3.1404": "ЕСТД. Формы и правила оформления технологических документов.",
}
