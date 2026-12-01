import os
import time

import pytest

from api import data
from api.client import BookingClient

MAX_RESPONSE_SECONDS = float(os.getenv("MAX_RESPONSE_SECONDS", "3"))


@pytest.mark.smoke
def test_create_booking_echoes_payload(client, cleanup):
    payload = data.booking()
    resp = client.create(payload)
    assert resp.status_code == 200
    body = resp.json()
    cleanup.append(body["bookingid"])
    assert body["booking"] == payload


@pytest.mark.smoke
def test_get_booking_returns_saved_data(client, make_booking):
    booking_id, payload = make_booking()
    resp = client.get(booking_id)
    assert resp.status_code == 200
    assert resp.json() == payload


def test_booking_without_optional_field(client, cleanup):
    payload = data.booking()
    payload.pop("additionalneeds")
    resp = client.create(payload)
    assert resp.status_code == 200
    cleanup.append(resp.json()["bookingid"])
    assert "additionalneeds" not in client.get(resp.json()["bookingid"]).json()


@pytest.mark.smoke
@pytest.mark.parametrize("auth", ["token-cookie", "basic-auth"])
def test_full_update(client, make_booking, auth_headers, credentials, auth):
    booking_id, _ = make_booking()
    headers = auth_headers if auth == "token-cookie" else BookingClient.basic_header(*credentials)
    new = data.booking(totalprice=420, depositpaid=False, additionalneeds="Late checkout")
    resp = client.update(booking_id, new, headers=headers)
    assert resp.status_code == 200
    assert resp.json() == new
    assert client.get(booking_id).json() == new


def test_partial_update_changes_only_given_fields(client, make_booking, auth_headers):
    booking_id, original = make_booking()
    resp = client.patch(booking_id, {"firstname": "Patched", "totalprice": 99}, headers=auth_headers)
    assert resp.status_code == 200
    saved = client.get(booking_id).json()
    assert saved["firstname"] == "Patched" and saved["totalprice"] == 99
    assert saved["lastname"] == original["lastname"]
    assert saved["bookingdates"] == original["bookingdates"]


@pytest.mark.smoke
def test_delete_removes_booking(client, auth_headers):
    resp = client.create(data.booking())
    booking_id = resp.json()["bookingid"]
    assert client.delete(booking_id, headers=auth_headers).ok
    assert client.get(booking_id).status_code == 404


@pytest.mark.parametrize("action", ["update", "patch", "delete"])
def test_changes_without_auth_are_refused(client, make_booking, action):
    booking_id, original = make_booking()
    if action == "update":
        resp = client.update(booking_id, data.booking())
    elif action == "patch":
        resp = client.patch(booking_id, {"firstname": "Hacker"})
    else:
        resp = client.delete(booking_id)
    assert resp.status_code == 403
    assert client.get(booking_id).json() == original, "Booking changed without authorisation"


def test_invalid_token_is_refused(client, make_booking):
    booking_id, _ = make_booking()
    resp = client.patch(booking_id, {"firstname": "X"}, headers=BookingClient.token_header("not-a-real-token"))
    assert resp.status_code == 403


def test_unknown_booking_returns_404(client):
    assert client.get(999_999_999).status_code == 404


def test_filter_by_name_finds_booking(client, make_booking):
    booking_id, payload = make_booking()
    resp = client.list_ids(firstname=payload["firstname"], lastname=payload["lastname"])
    assert resp.status_code == 200
    assert {"bookingid": booking_id} in resp.json()


def test_filter_by_unknown_name_returns_empty_list(client):
    resp = client.list_ids(firstname=data.unique_name("Nobody"))
    assert resp.status_code == 200
    assert resp.json() == []


def test_get_booking_is_fast_enough(client, make_booking):
    booking_id, _ = make_booking()
    start = time.perf_counter()
    client.get(booking_id)
    elapsed = time.perf_counter() - start
    assert elapsed < MAX_RESPONSE_SECONDS, f"GET took {elapsed:.2f}s (limit {MAX_RESPONSE_SECONDS}s)"
