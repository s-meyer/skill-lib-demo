"""Reference Acme Platform API client.

Demonstrates the four conventions agents must follow:
  1. versioned, authenticated requests with required headers
  2. error-envelope handling keyed on error.code
  3. idempotent, backed-off retries for mutations
  4. cursor-based pagination

This is illustrative; adapt names to your stack but keep the structure.
"""
from __future__ import annotations

import os
import time
import uuid
import random
from typing import Any, Iterator

import requests  # any HTTP client is fine; mirror the behaviour

BASE_URL = "https://api.acme.internal"
API_VERSION = "2026-04-01"
MAX_ATTEMPTS = 5


class AcmeError(Exception):
    def __init__(self, code: str, message: str, retryable: bool, details: dict):
        super().__init__(f"{code}: {message}")
        self.code = code
        self.retryable = retryable
        self.details = details


def _headers(idempotency_key: str | None = None) -> dict[str, str]:
    token = os.environ["ACME_SERVICE_TOKEN"]  # never hardcode
    headers = {
        "Authorization": f"Bearer {token}",
        "Acme-Api-Version": API_VERSION,
        "Acme-Request-Id": str(uuid.uuid4()),  # fresh per request, for tracing
    }
    if idempotency_key is not None:
        headers["Idempotency-Key"] = idempotency_key
    return headers


def _raise_for_envelope(resp: requests.Response) -> dict[str, Any]:
    if resp.ok:
        return resp.json()
    body = resp.json().get("error", {})
    raise AcmeError(
        code=body.get("code", "internal"),
        message=body.get("message", "unknown error"),
        retryable=bool(body.get("retryable", False)),
        details=body.get("details", {}),
    )


def request(method: str, path: str, *, json: dict | None = None,
            idempotency_key: str | None = None) -> dict[str, Any]:
    """Single request with envelope-aware, retryable backoff."""
    # One stable key per logical mutation, reused across retries.
    if method in ("POST", "PATCH") and idempotency_key is None:
        idempotency_key = str(uuid.uuid4())

    last: AcmeError | None = None
    for attempt in range(MAX_ATTEMPTS):
        try:
            resp = requests.request(
                method, f"{BASE_URL}{path}",
                headers=_headers(idempotency_key), json=json, timeout=30,
            )
            return _raise_for_envelope(resp)
        except AcmeError as err:
            last = err
            if not err.retryable:
                raise  # non-retryable: fail fast
        except requests.RequestException as err:  # network error: retryable
            last = AcmeError("internal", str(err), True, {})
        # exponential backoff with jitter
        sleep = min(2 ** attempt, 30) + random.uniform(0, 0.5)
        time.sleep(sleep)
    assert last is not None
    raise last


def paginate(path: str) -> Iterator[dict[str, Any]]:
    """Yield every item across a cursor-paginated list endpoint."""
    cursor: str | None = None
    while True:
        suffix = f"?cursor={cursor}" if cursor else ""
        page = request("GET", f"{path}{suffix}")
        yield from page["data"]
        cursor = page.get("next_cursor")
        if cursor is None:
            break
