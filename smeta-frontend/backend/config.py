import os
from pathlib import Path
from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parents[1]

for k in ("NO_PROXY", "no_proxy"):
    if k in os.environ:
        parts = [p.strip() for p in os.environ[k].split(",") if "::" not in p]
        os.environ[k] = ",".join(parts)

_demo_env = ROOT_DIR / ".env"
_root_env = ROOT_DIR.parent / ".env"
if _demo_env.exists():
    load_dotenv(_demo_env)
elif _root_env.exists():
    load_dotenv(_root_env)
else:
    load_dotenv()


def _split_csv(value: str) -> list[str]:
    return [item.strip() for item in value.split(",") if item.strip()]


SECRET_KEY = os.getenv("DEMO_SECRET_KEY", "change-me-before-demo")
DATABASE_PATH = ROOT_DIR / os.getenv("DEMO_DATABASE_PATH", "demo_data.sqlite3")
DAILY_DRAWING_LIMIT = int(os.getenv("DEMO_DAILY_DRAWING_LIMIT", "50"))
ALLOWED_ORIGINS = _split_csv(os.getenv("DEMO_ALLOWED_ORIGINS", ""))
API_BACKEND_URL = os.getenv("DEMO_API_BACKEND_URL", "http://127.0.0.1:8010").rstrip("/")
API_BACKEND_TIMEOUT_SECONDS = float(os.getenv("DEMO_API_BACKEND_TIMEOUT_SECONDS", "360.0"))

DEFAULT_COMPANY = os.getenv("DEMO_COMPANY", "Предприятие (Демо)")
DEFAULT_LOGIN = os.getenv("DEMO_ADMIN_LOGIN", "demo")
DEFAULT_PASSWORD = os.getenv("DEMO_ADMIN_PASSWORD", "demo12345")
UNLIMITED_LOGIN = os.getenv("DEMO_UNLIMITED_LOGIN", "admin")
UNLIMITED_PASSWORD = os.getenv("DEMO_UNLIMITED_PASSWORD", "admin12345")
# Логины с правами супер-админа (управление учётными записями). Регистр не важен. Через запятую.
SUPERADMIN_LOGINS = _split_csv(os.getenv("DEMO_SUPERADMIN_LOGINS", "admin"))

FRONTEND_DIR = ROOT_DIR / "frontend"
STATIC_DIR = FRONTEND_DIR / "static"
INDEX_HTML = FRONTEND_DIR / "index.html"
