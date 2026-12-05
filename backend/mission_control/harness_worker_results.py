"""Narrow client for Worker-owned HARNESS result recovery artifacts."""
from __future__ import annotations

import ipaddress
import hashlib
import hmac
import json
import re
from urllib.parse import urlsplit

import httpx

_REQUEST_ID = re.compile(r"^wrq_[a-f0-9]{32}$")
_OPAQUE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{7,127}$")
_SHA256 = re.compile(r"^[a-f0-9]{64}$")
_RECEIPT_SCHEMA = "worker.terminal-operation-receipt.v1"


def retained_result_getter(*, base_url: str, key: str, timeout_seconds: float = 2.0,
                           transport: httpx.BaseTransport | None = None):
    """Return a GET-only port bound to a loopback Worker and exact identities.

    The key is held by this closure and sent only to a literal loopback URL.
    Missing results return ``None``; protocol/transport failures raise so the
    caller can preserve the unresolved execution state without redispatch.
    """
    parsed = urlsplit(base_url)
    host = parsed.hostname
    if (parsed.scheme != "http" or not host or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in {"", "/"}):
        raise ValueError("HARNESS result recovery requires a plain loopback Worker base URL")
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = False
    if not loopback:
        raise ValueError("HARNESS result-recovery key may be sent only to loopback Worker")
    if not isinstance(key, str) or len(key) < 32:
        raise ValueError("Worker HARNESS result-recovery key is not configured")
    timeout = max(0.1, min(float(timeout_seconds), 10.0))
    root = f"http://{parsed.netloc}"

    def get(*, request_id: str, operation_id: str, authorization_id: str, reservation_id: str):
        if (not _REQUEST_ID.fullmatch(str(request_id))
                or not _OPAQUE_ID.fullmatch(str(operation_id))
                or not _OPAQUE_ID.fullmatch(str(authorization_id))
                or not _OPAQUE_ID.fullmatch(str(reservation_id))):
            raise ValueError("Worker result-recovery identities are invalid")
        with httpx.Client(timeout=timeout, trust_env=False, transport=transport) as client:
            response = client.get(
                f"{root}/v1/harness/results/{request_id}",
                headers={"X-Worker-Harness-Retention-Key": key},
            )
        if response.status_code == 404:
            return None
        if response.status_code != 200:
            raise RuntimeError(f"Worker HARNESS result retrieval returned HTTP {response.status_code}")
        try:
            record = response.json()
        except ValueError as exc:
            raise RuntimeError("Worker HARNESS result retrieval returned invalid JSON") from exc
        if (not isinstance(record, dict)
                or record.get("schema") != "worker.harness-result-retention.v1"
                or record.get("request_id") != request_id
                or record.get("operation_id") != operation_id
                or record.get("authorization_id") != authorization_id
                or record.get("reservation_id") != reservation_id):
            return None
        return record

    return get


def terminal_receipt_getter(*, base_url: str, key: str,
                            timeout_seconds: float = 2.0,
                            transport: httpx.BaseTransport | None = None):
    """Return a GET-only Worker receipt client with exact identity/HMAC checks."""
    parsed = urlsplit(base_url)
    host = parsed.hostname
    if (parsed.scheme != "http" or not host or parsed.username or parsed.password
            or parsed.query or parsed.fragment or parsed.path not in {"", "/"}):
        raise ValueError("HARNESS terminal receipt retrieval requires a plain loopback Worker URL")
    try:
        loopback = ipaddress.ip_address(host).is_loopback
    except ValueError:
        loopback = host.lower() == "localhost"
    if not loopback:
        raise ValueError("HARNESS receipt key may be sent only to loopback Worker")
    if not isinstance(key, str) or len(key) < 32:
        raise ValueError("Worker HARNESS receipt key is not configured")
    timeout = max(0.1, min(float(timeout_seconds), 10.0))
    root = f"http://{parsed.netloc}"

    def get(*, request_id: str, operation_id: str, authorization_id: str,
            reservation_id: str, mission_execution_id: str) -> dict | None:
        identities = (operation_id, authorization_id, reservation_id,
                      mission_execution_id)
        if (not _REQUEST_ID.fullmatch(str(request_id))
                or any(not _OPAQUE_ID.fullmatch(str(value)) for value in identities)):
            raise ValueError("Worker terminal-receipt identities are invalid")
        with httpx.Client(timeout=timeout, trust_env=False, transport=transport) as client:
            response = client.get(
                f"{root}/v1/harness/terminal-receipts/{request_id}",
                headers={"X-Worker-Harness-Retention-Key": key},
            )
        if response.status_code == 404:
            return None
        if response.status_code != 200:
            raise RuntimeError(f"Worker terminal-receipt retrieval returned HTTP {response.status_code}")
        try:
            stored = response.json()
        except ValueError as exc:
            raise RuntimeError("Worker terminal-receipt retrieval returned invalid JSON") from exc
        if not isinstance(stored, dict) or not isinstance(stored.get("receipt"), dict):
            return None
        receipt = stored["receipt"]
        digest = stored.get("receipt_sha256")
        signature = stored.get("authenticator_hmac_sha256")
        canonical = json.dumps(receipt, sort_keys=True, separators=(",", ":"), ensure_ascii=False)
        expected_digest = hashlib.sha256(canonical.encode("utf-8")).hexdigest()
        if (not _SHA256.fullmatch(str(digest or "")) or digest != expected_digest
                or not _SHA256.fullmatch(str(signature or ""))):
            return None
        expected_signature = hmac.new(
            key.encode("utf-8"), f"{_RECEIPT_SCHEMA}:{expected_digest}".encode("utf-8"),
            hashlib.sha256).hexdigest()
        if not hmac.compare_digest(str(signature), expected_signature):
            return None
        if (receipt.get("schema_version") != _RECEIPT_SCHEMA
                or receipt.get("worker_request_id") != request_id
                or receipt.get("operation_id") != operation_id
                or receipt.get("authorization_id") != authorization_id
                or receipt.get("reservation_id") != reservation_id
                or receipt.get("mission_execution_id") != mission_execution_id):
            return None
        expires = receipt.get("expires_at")
        try:
            from datetime import datetime, timezone
            expiry = datetime.fromisoformat(str(expires).replace("Z", "+00:00"))
            if expiry.tzinfo is None or expiry <= datetime.now(timezone.utc):
                return None
        except (TypeError, ValueError):
            return None
        return {"receipt": receipt, "receipt_sha256": expected_digest,
                "authenticity_verified": True}

    return get
