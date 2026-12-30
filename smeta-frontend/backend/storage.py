import csv
import hashlib
import io
import json
import os
import shutil
import sqlite3
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

from backend.config import ROOT_DIR

STORAGE_DIR = ROOT_DIR / "storage"
VERSION_STORAGE_DIR = STORAGE_DIR / "versions"
DRAWING_HISTORY_DB = STORAGE_DIR / "demo_history.sqlite3"
ENTERPRISE_SETTINGS_KEY = "enterprise_settings"
ECONOMICS_WORKSPACE_KEY_PREFIX = "economics_workspace:user:"


def _enterprise_key_for_user(user_id: int | None) -> str:
    if user_id is None:
        return ENTERPRISE_SETTINGS_KEY
    return f"{ENTERPRISE_SETTINGS_KEY}:user:{int(user_id)}"


def _economics_workspace_key(user_id: int) -> str:
    return f"{ECONOMICS_WORKSPACE_KEY_PREFIX}{int(user_id)}"


def _connect() -> sqlite3.Connection:
    STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    VERSION_STORAGE_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DRAWING_HISTORY_DB)
    conn.row_factory = sqlite3.Row
    return conn


def _now_iso() -> str:
    return datetime.now().isoformat(timespec="seconds")


def _safe_json_loads(raw: str | None, default):
    if not raw:
        return default
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        return default


def init_storage_db() -> None:
    with _connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS drawing_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                filename TEXT NOT NULL,
                version_number INTEGER NOT NULL,
                upload_date TEXT NOT NULL,
                user_name TEXT,
                comment TEXT,
                file_path TEXT NOT NULL,
                analysis_date TEXT,
                final_clean TEXT,
                result_text TEXT,
                tech_text TEXT,
                otk_text TEXT,
                glossary_text TEXT,
                economics_text TEXT,
                api_usage_json TEXT,
                nuances TEXT,
                tags_json TEXT,
                demo_user_id INTEGER,
                demo_login TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS detail_nuance_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                drawing_id INTEGER NOT NULL,
                changed_at TEXT NOT NULL,
                user_name TEXT,
                old_nuances TEXT,
                new_nuances TEXT,
                old_tags_json TEXT,
                new_tags_json TEXT
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS app_kv (
                key TEXT PRIMARY KEY,
                value TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS directory_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                catalog TEXT NOT NULL,
                category TEXT,
                record_key TEXT NOT NULL,
                record_value TEXT,
                price REAL,
                metadata_json TEXT,
                is_deleted INTEGER NOT NULL DEFAULT 0,
                version INTEGER NOT NULL DEFAULT 1,
                updated_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS audit_log (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                changed_at TEXT NOT NULL,
                user_name TEXT,
                role TEXT,
                action TEXT NOT NULL,
                catalog TEXT,
                record_id INTEGER,
                record_key TEXT,
                old_value TEXT,
                new_value TEXT,
                batch_id TEXT
            )
            """
        )
        existing_cols = {row[1] for row in conn.execute("PRAGMA table_info(drawing_history)").fetchall()}
        if "file_hash" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN file_hash TEXT")
        if "params_hash" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN params_hash TEXT")
        if "combined_hash" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN combined_hash TEXT")
        if "analysis_payload_json" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN analysis_payload_json TEXT")
        if "is_first_version" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN is_first_version INTEGER DEFAULT 0")
        if "first_version_id" not in existing_cols:
            conn.execute("ALTER TABLE drawing_history ADD COLUMN first_version_id INTEGER")

        conn.execute("CREATE INDEX IF NOT EXISTS idx_history_user ON drawing_history(demo_user_id, upload_date DESC)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_history_file_hash ON drawing_history(demo_user_id, file_hash)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_history_combined_hash ON drawing_history(demo_user_id, combined_hash)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_directory_catalog ON directory_records(catalog, is_deleted, record_key)")

        # Миграция существующих записей: вычисление file_hash и привязка первой версии
        try:
            legacy_rows = conn.execute("SELECT id, file_path, filename, version_number, demo_user_id FROM drawing_history WHERE file_hash IS NULL").fetchall()
            for l_row in legacy_rows:
                fp = Path(l_row["file_path"])
                if not fp.is_file():
                    alt_p = Path("D:" + str(fp)[2:]) if str(fp).startswith("C:") else Path("C:" + str(fp)[2:])
                    if alt_p.is_file():
                        fp = alt_p
                if fp.is_file():
                    try:
                        f_hash = hashlib.sha256(fp.read_bytes()).hexdigest()
                        conn.execute("UPDATE drawing_history SET file_hash = ? WHERE id = ?", (f_hash, l_row["id"]))
                    except Exception:
                        pass

            unmarked = conn.execute("SELECT id, demo_user_id, file_hash, filename, version_number FROM drawing_history WHERE first_version_id IS NULL").fetchall()
            for u in unmarked:
                f_row = conn.execute(
                    "SELECT id FROM drawing_history WHERE demo_user_id = ? AND (file_hash = ? OR (file_hash IS NULL AND filename = ?)) ORDER BY version_number ASC, id ASC LIMIT 1",
                    (u["demo_user_id"], u["file_hash"], u["filename"]),
                ).fetchone()
                if f_row:
                    f_id = f_row[0]
                    is_1st = 1 if f_id == u["id"] else 0
                    conn.execute("UPDATE drawing_history SET first_version_id = ?, is_first_version = ? WHERE id = ?", (f_id, is_1st, u["id"]))
        except Exception:
            pass
    _seed_directories()


def compute_drawing_file_hash(raw_bytes: bytes) -> str:
    """Вычисляет SHA-256 хэш содержимого файла чертежа."""
    return hashlib.sha256(raw_bytes).hexdigest()


def compute_params_hash(
    enterprise_settings: str | dict | None = None,
    economics_params: str | dict | None = None,
    tech_process: str | None = None,
    user_clarifications: str | list | dict | None = None,
    cad_context: str | None = None,
    tech_card_raw: bytes | None = None,
    assembly_parts_raw: list[bytes] | None = None,
    assembly_spec_raw: bytes | None = None,
) -> str:
    """
    Вычисляет нормализованный SHA-256 хэш сопутствующих параметров чертежа.
    Включает: параметры предприятия (ставки, накладные, рентабельность),
    экономические параметры (партии, цены материалов, припуски), техпроцесс,
    уточнения пользователя, CAD-контекст и техкарты.
    """
    def _norm(val: Any) -> str:
        if val is None:
            return ""
        if isinstance(val, (dict, list)):
            try:
                return json.dumps(val, sort_keys=True, ensure_ascii=False)
            except Exception:
                return str(val).strip()
        if isinstance(val, str):
            s = val.strip()
            if not s:
                return ""
            try:
                parsed = json.loads(s)
                return json.dumps(parsed, sort_keys=True, ensure_ascii=False)
            except Exception:
                return s
        return str(val).strip()

    parts = [
        "ent:" + _norm(enterprise_settings),
        "econ:" + _norm(economics_params),
        "proc:" + str(tech_process or "").strip().lower(),
        "clar:" + _norm(user_clarifications),
        "cad:" + str(cad_context or "").strip(),
    ]
    if tech_card_raw:
        parts.append("tc:" + hashlib.sha256(tech_card_raw).hexdigest())
    if assembly_parts_raw:
        parts.append("asm_parts:" + ",".join(hashlib.sha256(b).hexdigest() for b in assembly_parts_raw if b))
    if assembly_spec_raw:
        parts.append("asm_spec:" + hashlib.sha256(assembly_spec_raw).hexdigest())

    combined_str = "|".join(parts)
    return hashlib.sha256(combined_str.encode("utf-8")).hexdigest()


def compute_combined_hash(file_hash: str, params_hash: str) -> str:
    """Объединяет хэш файла чертежа и хэш сопутствующих параметров."""
    return hashlib.sha256(f"{file_hash}:{params_hash}".encode("utf-8")).hexdigest()


def find_first_version_for_drawing(user_id: int, file_hash: str) -> dict | None:
    """Находит первую выполненную версию анализа для данного чертежа."""
    init_storage_db()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM drawing_history
            WHERE demo_user_id = ? AND file_hash = ? AND analysis_date IS NOT NULL
            ORDER BY is_first_version DESC, version_number ASC, id ASC
            LIMIT 1
            """,
            (user_id, file_hash),
        ).fetchone()
    return dict(row) if row else None


def find_matching_drawing_analysis(user_id: int, file_hash: str, params_hash: str) -> dict | None:
    """
    Находит существующий завершённый анализ, если данные чертежа и сопутствующие параметры не изменились.
    В первую очередь опирается на первую версию выполненного анализа из базы данных.
    """
    init_storage_db()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT * FROM drawing_history
            WHERE demo_user_id = ? AND file_hash = ? AND params_hash = ? AND analysis_date IS NOT NULL
            ORDER BY is_first_version DESC, version_number ASC, id ASC
            LIMIT 1
            """,
            (user_id, file_hash, params_hash),
        ).fetchone()
    return dict(row) if row else None


def _version_number(filename: str, demo_user_id: int, file_hash: str | None = None) -> int:
    init_storage_db()
    with _connect() as conn:
        if file_hash:
            row = conn.execute(
                "SELECT COALESCE(MAX(version_number), 0) + 1 FROM drawing_history WHERE (filename = ? OR file_hash = ?) AND demo_user_id = ?",
                (filename, file_hash, demo_user_id),
            ).fetchone()
        else:
            row = conn.execute(
                "SELECT COALESCE(MAX(version_number), 0) + 1 FROM drawing_history WHERE filename = ? AND demo_user_id = ?",
                (filename, demo_user_id),
            ).fetchone()
    return int(row[0] if row else 1)


def _version_file_path(filename: str, version_number: int, demo_user_id: int) -> Path:
    base = Path(filename).stem
    ext = Path(filename).suffix
    safe_base = "".join(ch if ch.isalnum() or ch in (" ", ".", "_", "-") else "_" for ch in base).strip() or "drawing"
    return VERSION_STORAGE_DIR / f"user_{demo_user_id}_{safe_base}_v{version_number}{ext}"


def add_drawing_version(
    source_path: str,
    *,
    user_id: int,
    login: str,
    user_name: str = "",
    comment: str = "",
    file_hash: str | None = None,
    params_hash: str | None = None,
    combined_hash: str | None = None,
    first_version_id: int | None = None,
    is_first_version: int | None = None,
) -> dict:
    init_storage_db()
    source = Path(source_path)
    filename = source.name
    if not file_hash and source.is_file():
        file_hash = compute_drawing_file_hash(source.read_bytes())
    if file_hash and params_hash and not combined_hash:
        combined_hash = compute_combined_hash(file_hash, params_hash)

    first_v = find_first_version_for_drawing(user_id, file_hash) if file_hash else None
    if first_version_id is None:
        if first_v:
            first_version_id = first_v.get("first_version_id") or first_v["id"]
        else:
            first_version_id = None

    if is_first_version is None:
        is_first_version = 1 if (first_v is None) else 0

    version_number = _version_number(filename, user_id, file_hash)
    target = _version_file_path(filename, version_number, user_id)
    shutil.copy2(source, target)
    with _connect() as conn:
        cur = conn.execute(
            """
            INSERT INTO drawing_history
                (filename, version_number, upload_date, user_name, comment, file_path, demo_user_id, demo_login,
                 file_hash, params_hash, combined_hash, first_version_id, is_first_version)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                filename,
                version_number,
                _now_iso(),
                user_name,
                comment,
                str(target),
                user_id,
                login,
                file_hash,
                params_hash,
                combined_hash,
                first_version_id,
                is_first_version,
            ),
        )
        record_id = int(cur.lastrowid)
        if is_first_version and first_version_id is None:
            conn.execute("UPDATE drawing_history SET first_version_id = ? WHERE id = ?", (record_id, record_id))
    return get_drawing_history_record(record_id)


def save_drawing_analysis(
    record_id: int,
    analysis: dict,
    *,
    file_hash: str | None = None,
    params_hash: str | None = None,
    combined_hash: str | None = None,
    first_version_id: int | None = None,
    is_first_version: int | None = None,
) -> dict:
    init_storage_db()
    analysis_payload_json = json.dumps(analysis, ensure_ascii=False)
    with _connect() as conn:
        conn.execute(
            """
            UPDATE drawing_history
            SET analysis_date = ?,
                final_clean = ?,
                result_text = ?,
                tech_text = ?,
                otk_text = ?,
                glossary_text = ?,
                economics_text = ?,
                api_usage_json = ?,
                analysis_payload_json = ?,
                file_hash = COALESCE(?, file_hash),
                params_hash = COALESCE(?, params_hash),
                combined_hash = COALESCE(?, combined_hash),
                first_version_id = COALESCE(?, first_version_id),
                is_first_version = COALESCE(?, is_first_version)
            WHERE id = ?
            """,
            (
                _now_iso(),
                analysis.get("final_clean", ""),
                analysis.get("result_plain") or analysis.get("result_text", ""),
                analysis.get("tech") or analysis.get("tech_text", ""),
                analysis.get("otk") or analysis.get("otk_text", ""),
                analysis.get("glossary") or analysis.get("glossary_text", ""),
                analysis.get("economics") or analysis.get("economics_text", ""),
                json.dumps(analysis.get("api_usage") or {}, ensure_ascii=False),
                analysis_payload_json,
                file_hash,
                params_hash,
                combined_hash,
                first_version_id,
                is_first_version,
                record_id,
            ),
        )
    return get_drawing_history_record(record_id)


def get_drawing_history_record(record_id: int) -> dict:
    init_storage_db()
    with _connect() as conn:
        row = conn.execute(
            "SELECT * FROM drawing_history WHERE id = ?",
            (record_id,),
        ).fetchone()
    return dict(row) if row else {}


def list_user_history(user_id: int, filename: str | None = None) -> list[dict]:
    init_storage_db()
    query = "SELECT * FROM drawing_history WHERE demo_user_id = ?"
    params: list[Any] = [user_id]
    if filename:
        query += " AND filename = ?"
        params.append(filename)
    query += " ORDER BY datetime(upload_date) DESC, id DESC"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [dict(row) for row in rows]


def count_user_saved_reports(user_id: int) -> int:
    """Завершённые анализы с сохранённым текстом отчёта в истории демо."""
    init_storage_db()
    with _connect() as conn:
        row = conn.execute(
            """
            SELECT COUNT(*) AS n FROM drawing_history
            WHERE demo_user_id = ?
              AND TRIM(COALESCE(result_text, '')) != ''
            """,
            (user_id,),
        ).fetchone()
    return int(row["n"] if row else 0)


def _load_app_kv_dict(key: str) -> dict:
    init_storage_db()
    with _connect() as conn:
        row = conn.execute("SELECT value FROM app_kv WHERE key = ?", (key,)).fetchone()
    return _safe_json_loads(row["value"] if row else None, {})


def _save_app_kv_dict(key: str, data: dict) -> None:
    init_storage_db()
    with _connect() as conn:
        conn.execute(
            "INSERT INTO app_kv (key, value) VALUES (?, ?) ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, json.dumps(data, ensure_ascii=False)),
        )


def _enterprise_has_values(data: dict) -> bool:
    """Любое непустое поле (для миграции устаревшего глобального ключа)."""
    if not data:
        return False
    for value in data.values():
        if value is None:
            continue
        if str(value).strip():
            return True
    return False


def _enterprise_profile_initialized(data: dict) -> bool:
    """Профиль предприятия задан пользователем (не только дефолт 168 ч в working_hours)."""
    if not data:
        return False
    key_fields = (
        "employee_fot_per_month",
        "labor_cost_per_hour",
        "batch_size",
        "default_material_price_per_kg",
        "tool_cost_per_part",
        "consumables_cost_per_part",
        "overhead_percent",
    )
    if any(str(data.get(k) or "").strip() for k in key_fields):
        return True
    if str(data.get("material_prices_text") or "").strip():
        return True
    if str(data.get("tool_database_text") or "").strip():
        return True
    return False


def _economics_bundle_has_values(bundle: dict | None) -> bool:
    if not bundle or not isinstance(bundle, dict):
        return False
    tables = bundle.get("tables") or {}
    if not isinstance(tables, dict):
        return False
    norms = tables.get("norms") or {}
    if isinstance(norms, dict) and any(str(v).strip() for v in norms.values() if v is not None):
        return True
    materials = tables.get("materials") or {}
    if isinstance(materials, dict):
        form4 = materials.get("form4") or {}
        if isinstance(form4, dict):
            for section in (form4.get("section1") or [], form4.get("section2") or []):
                if section:
                    return True
        for key in ("form5", "form6"):
            if materials.get(key):
                return True
    labor = tables.get("labor") or {}
    if isinstance(labor, dict):
        if labor.get("salary") or labor.get("form7"):
            return True
    if tables.get("services"):
        return True
    if str(bundle.get("legacyText") or "").strip():
        return True
    return False


def load_enterprise_settings_dict(user_id: int | None = None) -> dict:
    data = _load_app_kv_dict(_enterprise_key_for_user(user_id))
    if user_id is not None and not _enterprise_profile_initialized(data):
        legacy = _load_app_kv_dict(ENTERPRISE_SETTINGS_KEY)
        if _enterprise_profile_initialized(legacy) or _enterprise_has_values(legacy):
            save_enterprise_settings_dict(legacy, user_id=user_id)
            return legacy
    return data


def save_enterprise_settings_dict(data: dict, *, user_id: int | None = None) -> None:
    _save_app_kv_dict(_enterprise_key_for_user(user_id), data or {})


def load_economics_workspace_bundle(user_id: int) -> dict | None:
    raw = _load_app_kv_dict(_economics_workspace_key(user_id))
    return raw if isinstance(raw, dict) and raw else None


def save_economics_workspace_bundle(user_id: int, bundle: dict) -> None:
    _save_app_kv_dict(_economics_workspace_key(user_id), bundle or {})


def ensure_demo_user_workspace(user_id: int) -> None:
    from backend.demo_workspace_seed import DEMO_ENTERPRISE

    ent = load_enterprise_settings_dict(user_id=user_id)
    if not _enterprise_profile_initialized(ent):
        save_enterprise_settings_dict(dict(DEMO_ENTERPRISE), user_id=user_id)
    # Полный комплект экономики подставляется клиентом из demo_korpus_workspace.js и сохраняется через API.


def ensure_user_test_empty_workspace(user_id: int) -> None:
    """Учётная запись для проверки пустого импорта — при каждом входе сбрасываем профиль."""
    from backend.demo_workspace_seed import EMPTY_ECONOMICS_BUNDLE

    save_enterprise_settings_dict({}, user_id=user_id)
    save_economics_workspace_bundle(user_id, dict(EMPTY_ECONOMICS_BUNDLE))


def ensure_workspace_profile_for_login(user_id: int, login: str) -> None:
    login_l = (login or "").strip().lower()
    if login_l == "demo":
        ensure_demo_user_workspace(user_id)
    elif login_l == "user_test":
        ensure_user_test_empty_workspace(user_id)


def csv_text_to_settings_block(raw: str) -> str:
    raw = (raw or "").strip()
    if not raw:
        return ""
    sample = raw[:2048]
    try:
        dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
        reader = csv.reader(io.StringIO(raw), dialect)
    except csv.Error:
        reader = csv.reader(io.StringIO(raw), delimiter=";")
    rows = [[cell.strip() for cell in row if cell.strip()] for row in reader]
    rows = [row for row in rows if row]
    if not rows:
        return ""
    header = rows[0]
    data_rows = rows[1:] if len(rows) > 1 else rows
    has_header = any(not _to_float(cell) for cell in header)
    if not has_header:
        data_rows = rows
        header = []
    return "\n".join(
        "; ".join(f"{key}: {value}" for key, value in zip(header, row)) if header and len(header) == len(row) else "; ".join(row)
        for row in data_rows
    )


def _to_float(value: Any) -> float | None:
    if value is None:
        return None
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value).strip().replace(" ", "").replace(",", ".")
    if not text:
        return None
    try:
        return float(text)
    except ValueError:
        return None


def _to_int(value: Any) -> int | None:
    number = _to_float(value)
    return int(round(number)) if number and number > 0 else None


@dataclass
class EnterpriseSettings:
    labor_cost_per_hour: float | None = None
    employee_fot_per_month: float | None = None
    working_hours_per_month: float | None = 168.0
    default_material_price_per_kg: float | None = None
    material_prices_text: str = ""
    tool_database_text: str = ""
    tool_cost_per_part: float | None = None
    consumables_cost_per_part: float | None = None
    overhead_percent: float | None = None
    batch_size: int | None = None

    @classmethod
    def from_dict(cls, raw: dict | None) -> "EnterpriseSettings":
        raw = raw or {}
        return cls(
            labor_cost_per_hour=_to_float(raw.get("labor_cost_per_hour")),
            employee_fot_per_month=_to_float(raw.get("employee_fot_per_month")),
            working_hours_per_month=_to_float(raw.get("working_hours_per_month")) or 168.0,
            default_material_price_per_kg=_to_float(raw.get("default_material_price_per_kg")),
            material_prices_text=str(raw.get("material_prices_text") or "").strip(),
            tool_database_text=str(raw.get("tool_database_text") or "").strip(),
            tool_cost_per_part=_to_float(raw.get("tool_cost_per_part")),
            consumables_cost_per_part=_to_float(raw.get("consumables_cost_per_part")),
            overhead_percent=_to_float(raw.get("overhead_percent")),
            batch_size=_to_int(raw.get("batch_size")),
        )

    def effective_labor_cost_per_hour(self) -> float:
        if self.labor_cost_per_hour and self.labor_cost_per_hour > 0:
            return self.labor_cost_per_hour
        if self.employee_fot_per_month and self.working_hours_per_month:
            return self.employee_fot_per_month / self.working_hours_per_month
        return 1200.0

    def to_dict(self) -> dict:
        data = self.to_storage_dict()
        data["effective_labor_cost_per_hour"] = self.effective_labor_cost_per_hour()
        return data

    def to_storage_dict(self) -> dict:
        return {
            "labor_cost_per_hour": self.labor_cost_per_hour,
            "employee_fot_per_month": self.employee_fot_per_month,
            "working_hours_per_month": self.working_hours_per_month,
            "default_material_price_per_kg": self.default_material_price_per_kg,
            "material_prices_text": self.material_prices_text,
            "tool_database_text": self.tool_database_text,
            "tool_cost_per_part": self.tool_cost_per_part,
            "consumables_cost_per_part": self.consumables_cost_per_part,
            "overhead_percent": self.overhead_percent,
            "batch_size": self.batch_size,
        }


PRESET_ENGINEERING_NUANCES = [
    {"tag": "тонкостенная", "text": "Тонкостенная деталь: высокий риск деформации при зажиме."},
    {"tag": "глубокое отверстие", "text": "Глубокое отверстие: контролировать увод сверла и отвод стружки."},
    {"tag": "точная посадка", "text": "Точная посадка: оставить припуск на чистовую операцию."},
    {"tag": "термообработка", "text": "Термообработка: предусмотреть деформации и припуск на последующую обработку."},
    {"tag": "контроль ОТК", "text": "Критичный контроль ОТК: определить метод измерения и контрольные точки."},
]


def get_preset_nuance_tags() -> list[dict]:
    return PRESET_ENGINEERING_NUANCES


def _parse_tags(tags) -> list[str]:
    if isinstance(tags, list):
        return [str(x).strip() for x in tags if str(x).strip()]
    if isinstance(tags, str):
        loaded = _safe_json_loads(tags, None)
        if isinstance(loaded, list):
            return [str(x).strip() for x in loaded if str(x).strip()]
        return [x.strip() for x in tags.split(",") if x.strip()]
    return []


def save_drawing_nuances(record_id: int, nuances: str, tags: list[str], user_name: str = "") -> dict:
    init_storage_db()
    new_tags_json = json.dumps(_parse_tags(tags), ensure_ascii=False)
    nuances = str(nuances or "").strip()
    with _connect() as conn:
        old = conn.execute("SELECT nuances, tags_json FROM drawing_history WHERE id = ?", (record_id,)).fetchone()
        conn.execute("UPDATE drawing_history SET nuances = ?, tags_json = ? WHERE id = ?", (nuances, new_tags_json, record_id))
        conn.execute(
            """
            INSERT INTO detail_nuance_history
                (drawing_id, changed_at, user_name, old_nuances, new_nuances, old_tags_json, new_tags_json)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (
                record_id,
                _now_iso(),
                user_name,
                old["nuances"] if old else "",
                nuances,
                old["tags_json"] if old else "[]",
                new_tags_json,
            ),
        )
    return get_drawing_history_record(record_id)


def list_nuance_history(record_id: int) -> list[dict]:
    init_storage_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT * FROM detail_nuance_history WHERE drawing_id = ? ORDER BY datetime(changed_at) DESC, id DESC",
            (record_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def check_similar_nuances(filename: str, tags: list[str] | None = None, exclude_id: int | None = None) -> list[dict]:
    init_storage_db()
    current_tags = set(_parse_tags(tags or []))
    stem_tokens = {token for token in Path(filename or "").stem.lower().replace("_", " ").replace("-", " ").split() if len(token) >= 4}
    matches = []
    with _connect() as conn:
        rows = conn.execute("SELECT id, filename, version_number, nuances, tags_json FROM drawing_history WHERE COALESCE(nuances, '') <> ''").fetchall()
    for row in rows:
        if exclude_id and row["id"] == exclude_id:
            continue
        row_tags = set(_parse_tags(row["tags_json"]))
        other_tokens = set(Path(row["filename"] or "").stem.lower().replace("_", " ").replace("-", " ").split())
        if (current_tags and row_tags.intersection(current_tags)) or (stem_tokens and stem_tokens.intersection(other_tokens)):
            matches.append({**dict(row), "tags": sorted(row_tags)})
    return matches[:5]


DIRECTORY_CATALOGS = ["Материалы", "Оборудование", "Инструмент", "ГОСТы"]
SEED_DIRECTORIES = [
    ("Материалы", "Стали", "Сталь 45", "ГОСТ 1050-2013, конструкционная углеродистая сталь", 120, {}),
    ("Материалы", "Стали", "40Х", "ГОСТ 4543-2016, легированная конструкционная сталь", 160, {}),
    ("Оборудование", "Станки", "Токарный станок с ЧПУ", "Для обработки тел вращения", None, {}),
    ("Оборудование", "Станки", "Фрезерный обрабатывающий центр", "Для фрезерования, сверления и растачивания", None, {"operation": "Фрезерование"}),
    ("Оборудование", "Станки", "Оптоволоконный станок лазерной резки с ЧПУ", "Для высокоточного раскроя листового и трубного проката", None, {"operation": "Лазерная резка"}),
    ("Инструмент", "Точение", "CNMG 120408", "Универсальная токарная пластина", None, {"operation": "Точение"}),
    ("Инструмент", "Фрезерование", "CoroMill 390", "Концевая фреза/корпусная система", None, {"operation": "Фрезерование"}),
    ("Инструмент", "Лазерная резка", "Лазерное сопло и защитная оптика", "Комплект сопел и защитных стекол лазерной оптической головки", None, {"operation": "Лазерная резка"}),
    ("ГОСТы", "ЕСКД", "ГОСТ 2.307", "Нанесение размеров и предельных отклонений", None, {}),
    ("ГОСТы", "ЕСТД", "ГОСТ 3.1404", "Формы и правила оформления технологических карт", None, {}),
]


def _seed_directories() -> None:
    with _connect() as conn:
        row = conn.execute("SELECT COUNT(*) FROM directory_records").fetchone()
        if row and int(row[0]) > 0:
            return
        for catalog, category, key, value, price, metadata in SEED_DIRECTORIES:
            conn.execute(
                """
                INSERT INTO directory_records
                    (catalog, category, record_key, record_value, price, metadata_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (catalog, category, key, value, price, json.dumps(metadata, ensure_ascii=False), _now_iso()),
            )


def _row_to_dict(row) -> dict:
    data = dict(row)
    data["metadata"] = _safe_json_loads(data.get("metadata_json"), {})
    return data


def list_directory_categories(catalog: str) -> list[str]:
    init_storage_db()
    with _connect() as conn:
        rows = conn.execute(
            "SELECT DISTINCT category FROM directory_records WHERE catalog = ? AND is_deleted = 0 AND COALESCE(category, '') <> '' ORDER BY category",
            (catalog,),
        ).fetchall()
    return [row[0] for row in rows]


def list_directory_records(catalog: str, search: str = "", category: str = "", include_deleted: bool = False) -> list[dict]:
    init_storage_db()
    where = ["catalog = ?"]
    params: list[Any] = [catalog]
    if not include_deleted:
        where.append("is_deleted = 0")
    if category:
        where.append("category = ?")
        params.append(category)
    if search:
        where.append("(record_key LIKE ? OR record_value LIKE ? OR category LIKE ?)")
        params.extend([f"%{search}%", f"%{search}%", f"%{search}%"])
    query = "SELECT * FROM directory_records WHERE " + " AND ".join(where) + " ORDER BY category, record_key"
    with _connect() as conn:
        rows = conn.execute(query, params).fetchall()
    return [_row_to_dict(row) for row in rows]


def get_directory_record(record_id: int) -> dict:
    init_storage_db()
    with _connect() as conn:
        row = conn.execute("SELECT * FROM directory_records WHERE id = ?", (record_id,)).fetchone()
    return _row_to_dict(row) if row else {}


def save_directory_record(
    *,
    catalog: str,
    category: str,
    record_key: str,
    record_value: str,
    price=None,
    metadata: dict | None = None,
    user_name: str = "",
    role: str = "",
    record_id: int | None = None,
) -> dict:
    init_storage_db()
    if catalog not in DIRECTORY_CATALOGS:
        raise ValueError(f"Неизвестный справочник: {catalog}")
    parsed_price = _to_float(price)
    metadata_json = json.dumps(metadata or {}, ensure_ascii=False)
    with _connect() as conn:
        if record_id:
            conn.execute(
                """
                UPDATE directory_records
                SET catalog = ?, category = ?, record_key = ?, record_value = ?, price = ?,
                    metadata_json = ?, version = version + 1, updated_at = ?, is_deleted = 0
                WHERE id = ?
                """,
                (catalog, category, record_key, record_value, parsed_price, metadata_json, _now_iso(), record_id),
            )
            saved_id = record_id
        else:
            cur = conn.execute(
                """
                INSERT INTO directory_records
                    (catalog, category, record_key, record_value, price, metadata_json, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (catalog, category, record_key, record_value, parsed_price, metadata_json, _now_iso()),
            )
            saved_id = int(cur.lastrowid)
        conn.execute(
            "INSERT INTO audit_log (changed_at, user_name, role, action, catalog, record_id, record_key, old_value, new_value) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)",
            (_now_iso(), user_name, role, "SAVE", catalog, saved_id, record_key, "", record_value),
        )
    return get_directory_record(saved_id)


def soft_delete_directory_record(record_id: int, user_name: str = "", role: str = "") -> None:
    init_storage_db()
    with _connect() as conn:
        conn.execute("UPDATE directory_records SET is_deleted = 1, version = version + 1, updated_at = ? WHERE id = ?", (_now_iso(), record_id))


def _read_csv_import(path: str) -> list[dict]:
    for encoding in ("utf-8-sig", "cp1251"):
        try:
            with open(path, "r", encoding=encoding, newline="") as f:
                sample = f.read(2048)
                f.seek(0)
                try:
                    dialect = csv.Sniffer().sniff(sample, delimiters=",;\t")
                except csv.Error:
                    dialect = csv.excel
                    dialect.delimiter = ";"
                return [dict(row) for row in csv.DictReader(f, dialect=dialect)]
        except UnicodeDecodeError:
            continue
    raise ValueError("Не удалось прочитать файл импорта")


def _pick(row: dict, *names: str):
    normalized = {str(k).strip().lower(): v for k, v in row.items()}
    for name in names:
        if name.lower() in normalized:
            return normalized[name.lower()]
    return ""


def import_directory_records(file_path: str, catalog: str, user_name: str = "", role: str = "") -> dict:
    rows = _read_csv_import(file_path)
    imported = 0
    errors = []
    for idx, row in enumerate(rows, start=2):
        key = str(_pick(row, "key", "name", "название", "наименование", "марка", "код") or "").strip()
        if not key:
            errors.append(f"Строка {idx}: нет ключевого поля")
            continue
        try:
            save_directory_record(
                catalog=catalog,
                category=str(_pick(row, "category", "категория", "группа", "раздел") or "").strip(),
                record_key=key,
                record_value=str(_pick(row, "value", "description", "описание", "значение") or "").strip(),
                price=_pick(row, "price", "цена", "стоимость"),
                metadata={"source_file": str(file_path)},
                user_name=user_name,
                role=role,
            )
            imported += 1
        except Exception as exc:
            errors.append(f"Строка {idx}: {exc}")
    return {"batch_id": None, "imported": imported, "errors": errors}


def rollback_last_import(user_name: str = "", role: str = "") -> dict:
    return {"rolled_back": 0, "batch_id": None}
