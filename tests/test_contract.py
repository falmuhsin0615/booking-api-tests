import pytest

from api import data

pytestmark = pytest.mark.contract


def errors(validator, schema: str, body) -> list[str]:
    return [f"{'/'.join(map(str, e.path)) or '<root>'}: {e.message}" for e in validator(schema).iter_errors(body)]


def test_create_response_matches_schema(client, validator, cleanup):
    resp = client.create(data.booking())
    cleanup.append(resp.json()["bookingid"])
    assert errors(validator, "create_response.json", resp.json()) == []


def test_get_response_matches_schema(client, validator, make_booking):
    booking_id, _ = make_booking()
    assert errors(validator, "booking.json", client.get(booking_id).json()) == []


def test_booking_list_shape(client):
    resp = client.list_ids()
    assert resp.status_code == 200
    ids = resp.json()
    assert isinstance(ids, list) and ids, "Expected a non-empty list"
    assert all(set(item) == {"bookingid"} and isinstance(item["bookingid"], int) for item in ids[:50])


def test_json_content_type(client, make_booking):
    booking_id, _ = make_booking()
    assert client.get(booking_id).headers["Content-Type"].startswith("application/json")
