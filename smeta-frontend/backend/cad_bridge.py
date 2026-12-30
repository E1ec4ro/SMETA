"""Сессии обмена данными с SolidWorks через файл-переносчик (JSON)."""

from __future__ import annotations

import json
import secrets
import threading
import time
from datetime import datetime, timezone
from typing import Any

from fastapi import Request

_LOCK = threading.Lock()
_BRIDGE_TTL_SEC = 48 * 3600
# bridge_id -> record
_bridges: dict[str, dict[str, Any]] = {}


def _purge_stale() -> None:
    now = time.time()
    dead = [bid for bid, rec in _bridges.items() if now - float(rec.get("created_at", 0)) > _BRIDGE_TTL_SEC]
    for bid in dead:
        _bridges.pop(bid, None)


def public_base_url(request: Request) -> str:
    ox = request.headers.get("x-forwarded-proto")
    host = request.headers.get("x-forwarded-host") or request.headers.get("host")
    if host:
        scheme = (ox or request.url.scheme or "https").split(",")[0].strip()
        return f"{scheme}://{host.split(',')[0].strip()}".rstrip("/")
    return str(request.base_url).rstrip("/")


def create_bridge(request: Request, user_id: int) -> tuple[str, dict[str, Any]]:
    _purge_stale()
    bridge_id = secrets.token_hex(16)
    submit_token = secrets.token_urlsafe(32)
    base = public_base_url(request)
    now = time.time()
    now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    rec: dict[str, Any] = {
        "user_id": int(user_id),
        "submit_token": submit_token,
        "state": "pending",
        "report_text": None,
        "message": "",
        "created_at": now,
    }
    with _LOCK:
        _bridges[bridge_id] = rec

    carrier: dict[str, Any] = {
        "format": "smart_engineer_cad_bridge",
        "version": 1,
        "bridge_id": bridge_id,
        "created_at": now_iso,
        "api_base": base,
        "instructions_ru": (
            "Файл в кодировке UTF-8 (перенос строк LF). Передайте его в макрос или надстройку SolidWorks "
            "для чтения данных с открытого чертежа. Сформируйте файл результата в формате JSON "
            "(поле report_text) и отправьте POST на endpoints.submit с заголовком X-Bridge-Token, "
            "равным полю submit_token ниже. Альтернатива — загрузить тот же JSON через веб-интерфейс сервиса."
        ),
        "endpoints": {
            "status": f"{base}/api/cad-bridge/{bridge_id}/status",
            "submit": f"{base}/api/cad-bridge/{bridge_id}/submit",
        },
        "submit_token": submit_token,
        "expected_result_shape": {
            "format": "smart_engineer_cad_result",
            "version": 1,
            "bridge_id": bridge_id,
            "report_text": "<текст отчёта, извлечённый из CAD>",
        },
    }
    return bridge_id, carrier


def get_bridge(bridge_id: str) -> dict[str, Any] | None:
    with _LOCK:
        rec = _bridges.get(bridge_id)
        return dict(rec) if rec else None


def authorize_bridge(rec: dict[str, Any], authorization: str, x_bridge_token: str | None) -> bool:
    tok_header = (x_bridge_token or "").strip()
    if tok_header and secrets.compare_digest(tok_header, rec["submit_token"]):
        return True
    scheme, _, bearer = authorization.partition(" ")
    if scheme.lower() != "bearer" or not bearer:
        return False
    b = bearer.strip()
    if secrets.compare_digest(b, rec["submit_token"]):
        return True
    try:
        from backend.security import decode_token

        payload = decode_token(b)
        return int(payload.get("user_id", -1)) == int(rec["user_id"])
    except Exception:
        return False


def status_for_user(bridge_id: str, user_id: int) -> dict[str, Any] | None:
    with _LOCK:
        rec = _bridges.get(bridge_id)
        if not rec or int(rec["user_id"]) != int(user_id):
            return None
        out = {
            "state": rec["state"],
            "message": rec.get("message") or "",
        }
        if rec["state"] == "completed" and rec.get("report_text"):
            out["report_text"] = rec["report_text"]
        return out


def complete_bridge(bridge_id: str, report_text: str) -> bool:
    with _LOCK:
        rec = _bridges.get(bridge_id)
        if not rec:
            return False
        rec["state"] = "completed"
        rec["report_text"] = report_text.strip()
        rec["message"] = "Данные от CAD получены"
        return True


def parse_uploaded_report(raw: bytes) -> str:
    text = raw.decode("utf-8", errors="replace").strip()
    if not text:
        return ""
    try:
        data = json.loads(text)
        if isinstance(data, dict):
            rt = data.get("report_text")
            if rt is not None:
                return str(rt).strip()
    except json.JSONDecodeError:
        pass
    return text
