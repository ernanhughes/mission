"""Narrow client for Worker-owned HARNESS result recovery artifacts."""
from __future__ import annotations

import ipaddress
import re
from urllib.parse import urlsplit

import httpx

_REQUEST_ID = re.compile(r"^wrq_[a-f0-9]{32}$")
_OPAQUE_ID = re.compile(r"^[A-Za-z0-9][A-Za-z0-9._:/-]{7,127}$")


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
