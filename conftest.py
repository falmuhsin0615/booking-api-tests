"""Shared fixtures: API client, auth token, and bookings that clean up after themselves."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pytest
from jsonschema import Draft202012Validator
from referencing import Registry, Resource

from api import data
from api.client import BookingClient

USERNAME = os.getenv("API_USERNAME", "admin")  # the API's public practice account
PASSWORD = os.getenv("API_PASSWORD", "password123")
SCHEMA_DIR = Path(__file__).parent / "schemas"


@pytest.fixture(scope="session")
def client() -> BookingClient:
    return BookingClient()


@pytest.fixture(scope="session")
def credentials() -> tuple[str, str]:
    return USERNAME, PASSWORD


@pytest.fixture(scope="session")
def token(client: BookingClient) -> str:
    resp = client.auth(USERNAME, PASSWORD)
    assert resp.status_code == 200, resp.text
    return resp.json()["token"]


@pytest.fixture(scope="session")
def auth_headers(token: str) -> dict[str, str]:
    return BookingClient.token_header(token)


@pytest.fixture
def make_booking(client: BookingClient, auth_headers: dict[str, str]):
    """Create bookings on demand; every booking made in a test is deleted afterwards."""
    created: list[int] = []

    def _make(**overrides) -> tuple[int, dict]:
        payload = data.booking(**overrides)
        resp = client.create(payload)
        assert resp.status_code == 200, f"Setup failed: {resp.status_code} {resp.text}"
        booking_id = resp.json()["bookingid"]
        created.append(booking_id)
        return booking_id, payload

    yield _make
    for booking_id in created:
        client.delete(booking_id, headers=auth_headers)


@pytest.fixture
def cleanup(client: BookingClient, auth_headers: dict[str, str]):
    """Register ids created directly in a test (e.g. validation tests) for deletion."""
    ids: list[int] = []
    yield ids
    for booking_id in ids:
        client.delete(booking_id, headers=auth_headers)


@pytest.fixture(scope="session")
def validator():
    schemas = {p.name: json.loads(p.read_text()) for p in SCHEMA_DIR.glob("*.json")}
    registry = Registry().with_resources(
        (name, Resource.from_contents(schema)) for name, schema in schemas.items()
    )

    def _validator(schema_name: str) -> Draft202012Validator:
        return Draft202012Validator(schemas[schema_name], registry=registry,
                                    format_checker=Draft202012Validator.FORMAT_CHECKER)

    return _validator
