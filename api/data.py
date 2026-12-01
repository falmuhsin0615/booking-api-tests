"""Test data builders: every booking gets a unique name so parallel or repeated runs never collide."""
from __future__ import annotations

import uuid
from datetime import date, timedelta


def unique_name(prefix: str = "QA") -> str:
    return f"{prefix}{uuid.uuid4().hex[:8]}"


def booking(**overrides) -> dict:
    checkin = date.today() + timedelta(days=30)
    payload = {
        "firstname": unique_name("Ana"),
        "lastname": unique_name("Tester"),
        "totalprice": 150,
        "depositpaid": True,
        "bookingdates": {
            "checkin": checkin.isoformat(),
            "checkout": (checkin + timedelta(days=2)).isoformat(),
        },
        "additionalneeds": "Breakfast",
    }
    payload.update(overrides)
    return payload
