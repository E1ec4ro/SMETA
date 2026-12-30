import sqlite3
from contextlib import contextmanager
from datetime import date, datetime, timezone
from typing import Iterator

from backend.config import (
    DATABASE_PATH,
    DEFAULT_COMPANY,
    DEFAULT_LOGIN,
    DEFAULT_PASSWORD,
    SUPERADMIN_LOGINS,
    UNLIMITED_LOGIN,
    UNLIMITED_PASSWORD,
)
from backend.security import hash_password, verify_password

_initialized = False

USER_TEST_LOGIN = "User_test"
USER_TEST_PASSWORD = "User_test-2026"
USER_TEST_DISPLAY = "Тест (пустые параметры)"

TEST_USERS = [
    ("techno-alpha", "Alpha-2026", "Техно Альфа"),
    ("techno-bravo", "Bravo-2026", "Техно Браво"),
    ("techno-vector", "Vector-2026", "Вектор Тест"),
    ("techno-orion", "Orion-2026", "Орион Тест"),
    ("techno-atlas", "Atlas-2026", "Атлас Тест"),
    ("techno-nord", "Nord-2026", "Норд Тест"),
    ("techno-impulse", "Impulse-2026", "Импульс Тест"),
    ("techno-kvant", "Kvant-2026", "Квант Тест"),
    ("techno-proton", "Proton-2026", "Протон Тест"),
    ("techno-sigma", "Sigma-2026", "Сигма Тест"),
]

# Безлимитные рабочие учётные записи (daily_limit_override = -1)
ANDROID_TECH_USERS = [
    ("enterprise", "Enterprise-2026", "Предприятие (Демо)"),
    ("demo_enterprise", "Enterprise-2026", "Предприятие (Демо)"),
]

STAFF_UNLIMITED_USERS = [
    ("techno-staff-01", "TStaff-2026-01", "Сотрудник 1"),
    ("techno-staff-02", "TStaff-2026-02", "Сотрудник 2"),
    ("techno-staff-03", "TStaff-2026-03", "Сотрудник 3"),
    ("techno-staff-04", "TStaff-2026-04", "Сотрудник 4"),
    ("techno-staff-05", "TStaff-2026-05", "Сотрудник 5"),
    ("techno-staff-06", "TStaff-2026-06", "Сотрудник 6"),
    ("techno-staff-07", "TStaff-2026-07", "Сотрудник 7"),
    ("techno-staff-08", "TStaff-2026-08", "Сотрудник 8"),
    ("techno-staff-09", "TStaff-2026-09", "Сотрудник 9"),
    ("techno-staff-10", "TStaff-2026-10", "Сотрудник 10"),
]


@contextmanager
def connect() -> Iterator[sqlite3.Connection]:
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def init_db() -> None:
    global _initialized
    with connect() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS companies (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                is_active INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                company_id INTEGER NOT NULL,
                login TEXT NOT NULL,
                display_name TEXT NOT NULL,
                password_hash TEXT NOT NULL,
                daily_limit_override INTEGER,
                is_active INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(company_id, login),
                FOREIGN KEY(company_id) REFERENCES companies(id)
            )
            """
        )
        existing_columns = {row[1] for row in conn.execute("PRAGMA table_info(users)").fetchall()}
        if "daily_limit_override" not in existing_columns:
            conn.execute("ALTER TABLE users ADD COLUMN daily_limit_override INTEGER")
        if "is_admin" not in existing_columns:
            conn.execute("ALTER TABLE users ADD COLUMN is_admin INTEGER NOT NULL DEFAULT 0")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS drawing_usage (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                usage_date TEXT NOT NULL,
                filename TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS login_events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                at TEXT NOT NULL,
                ip TEXT,
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
            """
        )
        conn.execute("CREATE INDEX IF NOT EXISTS idx_login_events_user ON login_events(user_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_drawing_usage_user ON drawing_usage(user_id)")
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS user_erp_settings (
                user_id INTEGER PRIMARY KEY,
                ciphertext TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
            """
        )
        ensure_default_users(conn)
        _apply_superadmin_flags(conn)
    _initialized = True


def _apply_superadmin_flags(conn: sqlite3.Connection) -> None:
    for raw in SUPERADMIN_LOGINS:
        login = raw.strip()
        if not login:
            continue
        conn.execute("UPDATE users SET is_admin = 1 WHERE LOWER(login) = LOWER(?)", (login,))


def ensure_db() -> None:
    if not _initialized:
        init_db()


def ensure_default_users(conn: sqlite3.Connection) -> None:
    target_comp = conn.execute(
        "SELECT id FROM companies WHERE name = ? OR name = 'Предприятие (Демо)'",
        (DEFAULT_COMPANY,),
    ).fetchone()
    demo_comp = conn.execute(
        "SELECT id FROM companies WHERE name = 'DEMO_COMPANY'"
    ).fetchone()

    if target_comp is None and demo_comp is not None:
        conn.execute("UPDATE companies SET name = ? WHERE id = ?", (DEFAULT_COMPANY, demo_comp["id"]))
        company_id = int(demo_comp["id"])
    elif target_comp is not None:
        company_id = int(target_comp["id"])
        if demo_comp is not None and int(demo_comp["id"]) != company_id:
            # Предотвращаем UNIQUE constraint failed (company_id, login) при слиянии
            conn.execute(
                """
                DELETE FROM users
                WHERE company_id = ? AND login IN (
                    SELECT login FROM users WHERE company_id = ?
                )
                """,
                (demo_comp["id"], company_id),
            )
            conn.execute("UPDATE users SET company_id = ? WHERE company_id = ?", (company_id, demo_comp["id"]))
            conn.execute("DELETE FROM companies WHERE id = ?", (demo_comp["id"],))
    else:
        cursor = conn.execute("INSERT INTO companies (name) VALUES (?)", (DEFAULT_COMPANY,))
        company_id = int(cursor.lastrowid)

    _upsert_user(conn, company_id, DEFAULT_LOGIN, DEFAULT_PASSWORD, "Demo User", None)
    _upsert_user(conn, company_id, USER_TEST_LOGIN, USER_TEST_PASSWORD, USER_TEST_DISPLAY, None)
    _upsert_user(conn, company_id, UNLIMITED_LOGIN, UNLIMITED_PASSWORD, "Unlimited Demo", -1)
    for login, password, display_name in ANDROID_TECH_USERS:
        _upsert_user(conn, company_id, login, password, display_name, -1)
    for login, password, display_name in TEST_USERS:
        _upsert_user(conn, company_id, login, password, display_name, None)
    for login, password, display_name in STAFF_UNLIMITED_USERS:
        _upsert_user(conn, company_id, login, password, display_name, -1)


def _upsert_user(
    conn: sqlite3.Connection,
    company_id: int,
    login: str,
    password: str,
    display_name: str,
    daily_limit_override: int | None,
) -> None:
    user = conn.execute(
        "SELECT id FROM users WHERE company_id = ? AND login = ?",
        (company_id, login),
    ).fetchone()
    if user is None:
        conn.execute(
            """
            INSERT INTO users (company_id, login, display_name, password_hash, daily_limit_override, is_admin)
            VALUES (?, ?, ?, ?, ?, 0)
            """,
            (company_id, login, display_name, hash_password(password), daily_limit_override),
        )
        return
    conn.execute(
        """
        UPDATE users
        SET display_name = ?, daily_limit_override = ?, password_hash = ?
        WHERE id = ?
        """,
        (display_name, daily_limit_override, hash_password(password), int(user["id"])),
    )


def log_user_login(user_id: int, client_ip: str | None = None) -> None:
    ensure_db()
    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with connect() as conn:
        conn.execute(
            "INSERT INTO login_events (user_id, at, ip) VALUES (?, ?, ?)",
            (user_id, at, (client_ip or "").strip() or None),
        )


def get_user_is_admin(user_id: int) -> bool:
    """Актуальное значение is_admin из БД (токены, выданные до появления поля, могли не содержать флаг)."""
    ensure_db()
    with connect() as conn:
        row = conn.execute(
            "SELECT is_admin FROM users WHERE id = ? AND is_active = 1",
            (user_id,),
        ).fetchone()
        return bool(row and row["is_admin"])


def authenticate_user(login: str, password: str) -> dict | None:
    ensure_db()
    with connect() as conn:
        row = conn.execute(
            """
            SELECT
                users.id AS user_id,
                users.company_id,
                users.login,
                users.display_name,
                users.password_hash,
                users.daily_limit_override,
                users.is_admin,
                companies.name AS company
            FROM users
            JOIN companies ON companies.id = users.company_id
            WHERE (LOWER(users.login) = LOWER(?) OR users.login = ? OR users.display_name = ?)
              AND companies.is_active = 1
              AND users.is_active = 1
            ORDER BY companies.id, users.id
            LIMIT 1
            """,
            (login.strip(), login.strip(), login.strip()),
        ).fetchone()
        if row is None or not verify_password(password, row["password_hash"]):
            return None
        return {
            "user_id": int(row["user_id"]),
            "company_id": int(row["company_id"]),
            "company": row["company"],
            "login": row["login"],
            "display_name": row["display_name"],
            "daily_limit_override": row["daily_limit_override"],
            "is_admin": bool(row["is_admin"]),
        }


def get_usage_count(user_id: int, usage_date: str | None = None) -> int:
    ensure_db()
    usage_date = usage_date or date.today().isoformat()
    with connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS count FROM drawing_usage WHERE user_id = ? AND usage_date = ?",
            (user_id, usage_date),
        ).fetchone()
        return int(row["count"] if row else 0)


def add_usage(user_id: int, filename: str, usage_date: str | None = None) -> int:
    ensure_db()
    usage_date = usage_date or date.today().isoformat()
    with connect() as conn:
        cursor = conn.execute(
            "INSERT INTO drawing_usage (user_id, usage_date, filename) VALUES (?, ?, ?)",
            (user_id, usage_date, filename),
        )
        return int(cursor.lastrowid)


def count_user_total_analyses(user_id: int) -> int:
    """Число запусков анализа (учёт квоты), включая ожидающие уточнений."""
    ensure_db()
    with connect() as conn:
        row = conn.execute(
            "SELECT COUNT(*) AS n FROM drawing_usage WHERE user_id = ?",
            (user_id,),
        ).fetchone()
        return int(row["n"] if row else 0)


def _default_company_id(conn: sqlite3.Connection) -> int:
    row = conn.execute("SELECT id FROM companies WHERE name = ?", (DEFAULT_COMPANY,)).fetchone()
    if row is None:
        c = conn.execute("INSERT INTO companies (name) VALUES (?)", (DEFAULT_COMPANY,))
        return int(c.lastrowid)
    return int(row["id"])


def admin_list_users() -> list[dict]:
    ensure_db()
    with connect() as conn:
        company_id = _default_company_id(conn)
        rows = conn.execute(
            """
            SELECT
                u.id,
                u.login,
                u.display_name,
                u.daily_limit_override,
                u.is_admin,
                u.is_active,
                u.created_at,
                (SELECT COUNT(*) FROM drawing_usage du WHERE du.user_id = u.id) AS total_analyses,
                (SELECT MAX(du.created_at) FROM drawing_usage du WHERE du.user_id = u.id) AS last_analysis_at,
                (SELECT MAX(le.at) FROM login_events le WHERE le.user_id = u.id) AS last_login_at,
                (SELECT COUNT(*) FROM login_events le WHERE le.user_id = u.id) AS login_count
            FROM users u
            WHERE u.company_id = ?
            ORDER BY u.id
            """,
            (company_id,),
        ).fetchall()
        today = date.today().isoformat()
        out: list[dict] = []
        for r in rows:
            uid = int(r["id"])
            used_today = get_usage_count(uid, today)
            eff_limit = r["daily_limit_override"]
            out.append(
                {
                    "id": uid,
                    "login": r["login"],
                    "display_name": r["display_name"],
                    "daily_limit_override": eff_limit,
                    "is_admin": bool(r["is_admin"]),
                    "is_active": bool(r["is_active"]),
                    "created_at": r["created_at"],
                    "total_analyses": int(r["total_analyses"] or 0),
                    "used_today": used_today,
                    "last_analysis_at": r["last_analysis_at"],
                    "last_login_at": r["last_login_at"],
                    "login_count": int(r["login_count"] or 0),
                }
            )
        return out


def admin_create_user(
    login: str,
    password: str,
    display_name: str,
    daily_limit_override: int | None,
    *,
    make_admin: bool = False,
) -> dict:
    ensure_db()
    login = login.strip()
    display_name = (display_name or "").strip() or login
    if len(login) < 2 or len(login) > 80:
        raise ValueError("Логин: от 2 до 80 символов")
    if len(password) < 6:
        raise ValueError("Пароль не короче 6 символов")
    with connect() as conn:
        company_id = _default_company_id(conn)
        exists = conn.execute(
            "SELECT id FROM users WHERE company_id = ? AND LOWER(login) = LOWER(?)",
            (company_id, login),
        ).fetchone()
        if exists:
            raise ValueError("Пользователь с таким логином уже существует")
        conn.execute(
            """
            INSERT INTO users (company_id, login, display_name, password_hash, daily_limit_override, is_admin, is_active)
            VALUES (?, ?, ?, ?, ?, ?, 1)
            """,
            (
                company_id,
                login,
                display_name,
                hash_password(password),
                daily_limit_override,
                1 if make_admin else 0,
            ),
        )
        uid = int(conn.execute("SELECT last_insert_rowid()").fetchone()[0])
    users = admin_list_users()
    for u in users:
        if u["id"] == uid:
            return u
    raise RuntimeError("Не удалось прочитать созданного пользователя")


def admin_deactivate_user(user_id: int, actor_user_id: int) -> None:
    ensure_db()
    if user_id == actor_user_id:
        raise ValueError("Нельзя отключить собственную учётную запись")
    with connect() as conn:
        row = conn.execute(
            "SELECT is_admin, is_active FROM users WHERE id = ?",
            (user_id,),
        ).fetchone()
        if row is None:
            raise ValueError("Пользователь не найден")
        if not row["is_active"]:
            raise ValueError("Учётная запись уже отключена")
        if row["is_admin"]:
            cnt = conn.execute(
                "SELECT COUNT(*) AS c FROM users WHERE is_admin = 1 AND is_active = 1",
            ).fetchone()
            if int(cnt["c"] or 0) <= 1:
                raise ValueError("Нельзя отключить последнего администратора")
        conn.execute("UPDATE users SET is_active = 0 WHERE id = ?", (user_id,))


def save_user_erp_ciphertext(user_id: int, ciphertext: str) -> None:
    ensure_db()
    from datetime import datetime, timezone

    at = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO user_erp_settings (user_id, ciphertext, updated_at)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id) DO UPDATE SET
                ciphertext = excluded.ciphertext,
                updated_at = excluded.updated_at
            """,
            (user_id, ciphertext, at),
        )


def get_user_erp_ciphertext(user_id: int) -> str | None:
    ensure_db()
    with connect() as conn:
        row = conn.execute(
            "SELECT ciphertext FROM user_erp_settings WHERE user_id = ?",
            (user_id,),
        ).fetchone()
    if not row:
        return None
    return str(row["ciphertext"])


def delete_user_erp_settings(user_id: int) -> None:
    ensure_db()
    with connect() as conn:
        conn.execute("DELETE FROM user_erp_settings WHERE user_id = ?", (user_id,))
