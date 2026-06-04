"""HTTP API client with retry, logging, and response wrapping.

This module provides a reusable ``APIClient`` class that encapsulates
common REST operations (GET / POST / PUT / PATCH / DELETE) and adds:

* Automatic retry on transient failures
* Per-request logging of method, URL, status, and duration
* A thin ``Response`` wrapper for convenient assertions
"""

from __future__ import annotations

import time
from dataclasses import dataclass
from typing import Any

import requests
from requests.exceptions import RequestException

from core.logger import get_logger

logger = get_logger("api_client")


@dataclass
class Response:
    """Lightweight wrapper around ``requests.Response``."""

    status_code: int
    json_body: Any
    headers: dict
    elapsed_ms: float
    raw: requests.Response

    @property
    def ok(self) -> bool:
        return 200 <= self.status_code < 300


class APIClient:
    """Stateful HTTP client bound to a base URL."""

    def __init__(
        self,
        base_url: str,
        timeout: int = 10,
        retry_count: int = 2,
        verify_ssl: bool = True,
    ):
        self.base_url = base_url.rstrip("/")
        self.timeout = timeout
        self.retry_count = retry_count
        self.verify_ssl = verify_ssl
        self.session = requests.Session()
        self.session.verify = verify_ssl
        self.session.headers.update({
            "Content-Type": "application/json",
            "Accept": "application/json",
        })

    # -- public API ---------------------------------------------------------

    def get(self, path: str, params: dict | None = None, **kwargs) -> Response:
        return self._request("GET", path, params=params, **kwargs)

    def post(self, path: str, json: dict | None = None, **kwargs) -> Response:
        return self._request("POST", path, json=json, **kwargs)

    def put(self, path: str, json: dict | None = None, **kwargs) -> Response:
        return self._request("PUT", path, json=json, **kwargs)

    def patch(self, path: str, json: dict | None = None, **kwargs) -> Response:
        return self._request("PATCH", path, json=json, **kwargs)

    def delete(self, path: str, **kwargs) -> Response:
        return self._request("DELETE", path, **kwargs)

    # -- internals ----------------------------------------------------------

    def _request(self, method: str, path: str, **kwargs) -> Response:
        url = f"{self.base_url}{path}"
        kwargs.setdefault("timeout", self.timeout)

        last_exc: Exception | None = None
        for attempt in range(1, self.retry_count + 1):
            try:
                logger.debug(
                    "[%s] %s (attempt %d/%d)", method, url, attempt, self.retry_count
                )
                start = time.perf_counter()
                raw = self.session.request(method, url, **kwargs)
                elapsed_ms = (time.perf_counter() - start) * 1000

                logger.info(
                    "[%s] %s -> %d (%.0f ms)", method, url, raw.status_code, elapsed_ms
                )

                json_body = None
                if raw.text:
                    try:
                        json_body = raw.json()
                    except ValueError:
                        json_body = raw.text

                return Response(
                    status_code=raw.status_code,
                    json_body=json_body,
                    headers=dict(raw.headers),
                    elapsed_ms=elapsed_ms,
                    raw=raw,
                )
            except RequestException as exc:
                last_exc = exc
                logger.warning(
                    "[%s] %s attempt %d failed: %s", method, url, attempt, exc
                )
                if attempt < self.retry_count:
                    time.sleep(1 * attempt)  # simple linear back-off

        raise last_exc  # type: ignore[misc]

    def close(self):
        self.session.close()
