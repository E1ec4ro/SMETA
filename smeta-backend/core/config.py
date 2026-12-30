import os
from pathlib import Path
from dotenv import load_dotenv

for k in ("NO_PROXY", "no_proxy", "HTTP_PROXY", "http_proxy", "HTTPS_PROXY", "https_proxy"):
    if k in os.environ:
        parts = [p.strip() for p in os.environ[k].split(",") if not p.strip().startswith(":") and "::" not in p]
        os.environ[k] = ",".join(parts)

# Гарантированная загрузка .env из папки модуля или корня проекта
_curr_env = Path(__file__).resolve().parent / ".env"
_root_env = Path(__file__).resolve().parents[1] / ".env"
if _curr_env.exists():
    load_dotenv(_curr_env)
elif _root_env.exists():
    load_dotenv(_root_env)
else:
    load_dotenv()


def _normalize_openai_base_url(url: str) -> str:
    if not url:
        return url
    normalized = url.strip().rstrip("/")
    while normalized.endswith("/chat/completions"):
        normalized = normalized[: -len("/chat/completions")].rstrip("/")
    return normalized.rstrip("/") + "/"


# --- КОНФИГУРАЦИЯ API ---
API_KEY = os.getenv("API_KEY", "ollama_local_key")
BASE_URL = _normalize_openai_base_url(os.getenv("BASE_URL", "http://127.0.0.1:11434/v1"))
MODEL_PRIMARY = os.getenv("MODEL_PRIMARY", "qwen2.5-coder:14b")
MODEL_CHECKER = os.getenv("MODEL_CHECKER", "qwen2.5-coder:14b")
MODEL_FALLBACK = os.getenv("MODEL_FALLBACK", MODEL_PRIMARY)
MODEL_VISION = os.getenv("MODEL_VISION", "").strip()
LLM_TIMEOUT_SECONDS = float(os.getenv("LLM_TIMEOUT_SECONDS", "300.0"))
LLM_MAX_RETRIES = int(os.getenv("LLM_MAX_RETRIES", "3"))

# --- ПАРАМЕТРЫ WEB API ---
MAX_UPLOAD_BYTES = int(os.getenv("MAX_UPLOAD_BYTES", str(15 * 1024 * 1024)))
# Макс. символов извлечённого текста ТК, уходящих в промпт (защита от переполнения контекста).
TECH_CARD_MAX_CHARS = int(os.getenv("TECH_CARD_MAX_CHARS", "24000"))
# Макс. длина текста из JSON «Экономические параметры» в промпте ИИ.
ECONOMICS_BUNDLE_MAX_CHARS = int(os.getenv("ECONOMICS_BUNDLE_MAX_CHARS", "16000"))
# Макс. размер сырого JSON economics_params из multipart (защита от злоупотребления).
ECONOMICS_PARAMS_FORM_MAX_CHARS = int(os.getenv("ECONOMICS_PARAMS_FORM_MAX_CHARS", str(512 * 1024)))
# Лимиты CAD JSON из demo DWG-анализатора (Form cad_context).
CAD_CONTEXT_MAX_CHARS = int(os.getenv("CAD_CONTEXT_MAX_CHARS", str(2 * 1024 * 1024)))
# Максимальный размер JSON (после компактизации entity_dump), отдаваемый в отдельный CAD summary LLM.
CAD_AI_SUMMARY_MAX_JSON_CHARS = int(os.getenv("CAD_AI_SUMMARY_MAX_JSON_CHARS", str(280_000)))
# Лимит токенов ответа модели для вкладки CAD (очень короткий вывод даёт обрывы вроде «2. ТПКО: М»).
CAD_AI_SUMMARY_MAX_OUTPUT_TOKENS = int(os.getenv("CAD_AI_SUMMARY_MAX_OUTPUT_TOKENS", str(16384)))
DAILY_REQUEST_LIMIT = int(os.getenv("DAILY_REQUEST_LIMIT", "100"))
MAX_PARALLEL_ANALYSES = int(os.getenv("MAX_PARALLEL_ANALYSES", "3"))
ANALYZE_CACHE_TTL_SECONDS = int(os.getenv("ANALYZE_CACHE_TTL_SECONDS", "3600"))
CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
PRODUCTION_CORS_ALLOWED_ORIGINS = [
    origin.strip()
    for origin in os.getenv("PRODUCTION_CORS_ALLOWED_ORIGINS", "").split(",")
    if origin.strip()
]
CORS_ALLOW_CREDENTIALS = os.getenv("CORS_ALLOW_CREDENTIALS", "false").lower() == "true"
APP_ENV = os.getenv("APP_ENV", "development").strip().lower()
IS_PRODUCTION = APP_ENV in {"prod", "production"}
# В ответе 400 по preview/analyze показывать текст исключения (удобно для отладки на сервере; в публичном проде можно выключить).
EXPOSE_UPLOAD_ERRORS = os.getenv("EXPOSE_UPLOAD_ERRORS", "true").strip().lower() in {"1", "true", "yes"}
EFFECTIVE_CORS_ALLOWED_ORIGINS = (
    PRODUCTION_CORS_ALLOWED_ORIGINS if IS_PRODUCTION else CORS_ALLOWED_ORIGINS
)
REDIS_URL = os.getenv("REDIS_URL", "")

# --- СТОИМОСТЬ НОРМО-ЧАСА ---
LABOR_COST_PER_HOUR = 1200  # руб/час
