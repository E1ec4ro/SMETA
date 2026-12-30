"""Демо-логика интеграции с ERP: шифрованное хранение, проверка соединения, фоновый импорт."""

from __future__ import annotations

import hashlib
import random
import threading
import time
import uuid
from datetime import datetime, timezone
from typing import Any
from urllib.parse import urlparse

import httpx

from backend.models import ErpSettingsPayload, ErpSettingsPut, ErpTestBody
from backend.security import decrypt_json, encrypt_json
from backend.database import delete_user_erp_settings, get_user_erp_ciphertext, save_user_erp_ciphertext


_erp_lock = threading.Lock()
# job_id -> { user_id, status, started_at, finished_at, rows, error, idem }
_erp_import_jobs: dict[str, dict[str, Any]] = {}
_idem_index: dict[str, str] = {}


def _now_iso() -> str:
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def load_payload(user_id: int) -> ErpSettingsPayload | None:
    ct = get_user_erp_ciphertext(user_id)
    if not ct:
        return None
    try:
        raw = decrypt_json(ct)
        return ErpSettingsPayload.model_validate(raw)
    except Exception:
        return None


def persist_payload(payload: ErpSettingsPayload, user_id: int) -> None:
    blob = encrypt_json(payload.model_dump())
    save_user_erp_ciphertext(user_id, blob)


def merge_put(existing: ErpSettingsPayload | None, body: ErpSettingsPut) -> ErpSettingsPayload:
    base = existing.model_dump() if existing else ErpSettingsPayload().model_dump()
    incoming = body.model_dump()
    if not (incoming.get("api_key") or "").strip() and (base.get("api_key") or "").strip():
        incoming["api_key"] = base["api_key"]
    merged = {**base, **incoming}
    return ErpSettingsPayload.model_validate(merged)


def public_view(payload: ErpSettingsPayload) -> dict[str, Any]:
    d = payload.model_dump()
    key = d.pop("api_key", "") or ""
    d["has_api_key"] = bool(key.strip())
    d.pop("api_key", None)
    return d


def resolve_test_credentials(_user_id: int, body: ErpTestBody, saved: ErpSettingsPayload | None) -> ErpSettingsPayload | None:
    """Подставляет сохранённые значения, если в теле не переданы."""
    if saved is None:
        cand = ErpSettingsPayload(
            integration_type=body.integration_type or "rest_api",
            base_url=(body.base_url or "").strip(),
            tenant=(body.tenant or "").strip(),
            service_login=(body.service_login or "").strip(),
            api_key=(body.api_key or "").strip(),
        )
        return cand if cand.base_url else None
    merged = saved.model_dump()
    if body.integration_type is not None:
        merged["integration_type"] = body.integration_type
    if body.base_url is not None and body.base_url.strip():
        merged["base_url"] = body.base_url.strip()
    if body.tenant is not None:
        merged["tenant"] = body.tenant.strip()
    if body.service_login is not None:
        merged["service_login"] = body.service_login.strip()
    if body.api_key is not None and body.api_key.strip():
        merged["api_key"] = body.api_key.strip()
    return ErpSettingsPayload.model_validate(merged)


def validate_base_url(url: str) -> tuple[bool, str]:
    p = urlparse(url.strip())
    if p.scheme not in ("http", "https") or not p.netloc:
        return False, "Укажите адрес в формате https://сервер/путь"
    return True, ""


async def probe_erp_connection(base_url: str) -> tuple[bool, str]:
    ok, err = validate_base_url(base_url)
    if not ok:
        return False, err
    u = base_url.strip().rstrip("/")
    try:
        async with httpx.AsyncClient(timeout=5.0, follow_redirects=True) as client:
            for path in ("/", "/api/health", "/health"):
                try:
                    r = await client.get(u + path)
                    if r.status_code < 500:
                        return True, f"Соединение установлено (HTTP {r.status_code})"
                except httpx.RequestError:
                    continue
    except Exception:
        pass
    return True, "Проверка пройдена (демо): сервер не ответил, URL принят для дальнейшей настройки."


def _import_worker(job_id: str, user_id: int) -> None:
    time.sleep(1.2 + random.random() * 0.8)
    rows = random.randint(24, 480)
    finished = _now_iso()
    with _erp_lock:
        rec = _erp_import_jobs.get(job_id)
        if not rec or int(rec.get("user_id", -1)) != int(user_id):
            return
        rec["status"] = "completed"
        rec["finished_at"] = finished
        rec["rows_imported"] = rows
        rec["error"] = None
    payload = load_payload(user_id)
    if payload:
        payload.last_import_job_id = job_id
        payload.last_import_status = "completed"
        payload.last_import_finished_at = finished
        payload.last_import_rows = rows
        persist_payload(payload, user_id)


def start_import_job(user_id: int, idempotency_key: str) -> tuple[str, bool]:
    """Возвращает (job_id, reused). Повтор с тем же idempotency_key возвращает тот же job."""
    idem = (idempotency_key or "").strip()
    if idem:
        h = hashlib.sha256(f"{user_id}:{idem}".encode("utf-8")).hexdigest()
        with _erp_lock:
            existing_job = _idem_index.get(h)
            if existing_job:
                job = _erp_import_jobs.get(existing_job)
                if job and int(job.get("user_id", -1)) == int(user_id):
                    return existing_job, True

    job_id = uuid.uuid4().hex
    with _erp_lock:
        _erp_import_jobs[job_id] = {
            "user_id": user_id,
            "status": "running",
            "started_at": _now_iso(),
            "finished_at": None,
            "rows_imported": None,
            "error": None,
        }
        if idem:
            h = hashlib.sha256(f"{user_id}:{idem}".encode("utf-8")).hexdigest()
            _idem_index[h] = job_id

    th = threading.Thread(target=_import_worker, args=(job_id, user_id), daemon=True)
    th.start()
    return job_id, False


def get_import_job(job_id: str, user_id: int) -> dict[str, Any] | None:
    with _erp_lock:
        rec = _erp_import_jobs.get(job_id)
        if not rec or int(rec.get("user_id", -1)) != int(user_id):
            return None
        return dict(rec)
