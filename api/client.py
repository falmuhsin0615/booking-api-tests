"""Thin client for the Restful-Booker API (https://restful-booker.herokuapp.com/apidoc).

Tests talk to the API only through this class, so an endpoint or auth change is fixed in one place.
"""
from __future__ import annotations

import base64
import os

import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

BASE_URL = os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")
TIMEOUT = float(os.getenv("API_TIMEOUT", "30"))


class BookingClient:
    def __init__(self, base_url: str = BASE_URL) -> None:
        self.base_url = base_url.rstrip("/")
        self.session = requests.Session()
        self.session.headers.update({"Content-Type": "application/json", "Accept": "application/json"})
        # The free host sometimes answers 502/503 while waking up; retry only idempotent requests.
        retry = Retry(total=3, backoff_factor=1, status_forcelist=[502, 503, 504],
                      allowed_methods=["GET", "HEAD", "PUT", "DELETE"])
        self.session.mount("https://", HTTPAdapter(max_retries=retry))

    def _url(self, path: str) -> str:
        return f"{self.base_url}{path}"

    # --- health and auth -------------------------------------------------
    def ping(self) -> requests.Response:
        return self.session.get(self._url("/ping"), timeout=TIMEOUT)

    def auth(self, username: str, password: str) -> requests.Response:
        return self.session.post(self._url("/auth"), json={"username": username, "password": password},
                                 timeout=TIMEOUT)

    @staticmethod
    def token_header(token: str) -> dict[str, str]:
        return {"Cookie": f"token={token}"}

    @staticmethod
    def basic_header(username: str, password: str) -> dict[str, str]:
        encoded = base64.b64encode(f"{username}:{password}".encode()).decode()
        return {"Authorization": f"Basic {encoded}"}

    # --- bookings --------------------------------------------------------
    def list_ids(self, **filters: str) -> requests.Response:
        return self.session.get(self._url("/booking"), params=filters, timeout=TIMEOUT)

    def get(self, booking_id: int) -> requests.Response:
        return self.session.get(self._url(f"/booking/{booking_id}"), timeout=TIMEOUT)

    def create(self, payload: dict) -> requests.Response:
        return self.session.post(self._url("/booking"), json=payload, timeout=TIMEOUT)

    def update(self, booking_id: int, payload: dict, headers: dict | None = None) -> requests.Response:
        return self.session.put(self._url(f"/booking/{booking_id}"), json=payload, headers=headers or {},
                                timeout=TIMEOUT)

    def patch(self, booking_id: int, payload: dict, headers: dict | None = None) -> requests.Response:
        return self.session.patch(self._url(f"/booking/{booking_id}"), json=payload, headers=headers or {},
                                  timeout=TIMEOUT)

    def delete(self, booking_id: int, headers: dict | None = None) -> requests.Response:
        return self.session.delete(self._url(f"/booking/{booking_id}"), headers=headers or {}, timeout=TIMEOUT)
