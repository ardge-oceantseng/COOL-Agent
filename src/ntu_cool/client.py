from __future__ import annotations

import time
from typing import Any

import requests

from ntu_cool.errors import (
    PermissionDeniedError,
    RateLimitError,
    SessionExpiredError,
)
from ntu_cool.session import Session

BASE_URL = "https://cool.ntu.edu.tw/api/v1"
UA = (
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)


class CanvasClient:
    def __init__(self, session: Session, min_interval_ms: int = 200) -> None:
        self._min_interval = min_interval_ms / 1000
        self._last_call_at: float = 0.0
        self._probing = False
        self._http = requests.Session()
        self._http.headers.update({"User-Agent": UA, "Accept": "application/json"})
        for name, value in session.cookies.items():
            self._http.cookies.set(name, value, domain="cool.ntu.edu.tw")

    def get(self, path: str, params: dict[str, Any] | None = None) -> Any:
        self._throttle()
        response = self._http.get(f"{BASE_URL}{path}", params=params, timeout=30)
        self._handle_errors(response)
        return response.json()

    def get_paginated(self, path: str, params: dict[str, Any] | None = None) -> list[Any]:
        items: list[Any] = []
        url: str | None = f"{BASE_URL}{path}"
        next_params = params
        while url:
            self._throttle()
            response = self._http.get(url, params=next_params, timeout=30)
            self._handle_errors(response)
            items.extend(response.json())
            url = response.links.get("next", {}).get("url")
            next_params = None
        return items

    def _throttle(self) -> None:
        elapsed = time.monotonic() - self._last_call_at
        if elapsed < self._min_interval:
            time.sleep(self._min_interval - elapsed)
        self._last_call_at = time.monotonic()

    def _handle_errors(self, response: requests.Response) -> None:
        if response.status_code == 401:
            # Canvas returns 401 both for expired sessions and for forbidden
            # resources (e.g. course Files tab hidden). Probe /users/self to
            # distinguish — when probing, skip the probe to avoid recursion.
            if self._probing or self._session_probe_failed():
                raise SessionExpiredError("canvas session expired")
            raise PermissionDeniedError(f"not authorized for {response.url}")
        if response.status_code == 429:
            retry_after = int(response.headers.get("Retry-After", "60"))
            raise RateLimitError(f"rate limited; retry after {retry_after}s")
        response.raise_for_status()

    def _session_probe_failed(self) -> bool:
        self._probing = True
        try:
            probe = self._http.get(f"{BASE_URL}/users/self", timeout=10)
            return probe.status_code != 200
        finally:
            self._probing = False
