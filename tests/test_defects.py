"""Known defects, documented in BUGS.md.

Each test asserts the CORRECT behaviour and is marked xfail(strict=True):
  * while the bug exists the test is reported as "xfailed" (expected failure) and the build stays green;
  * once the bug is fixed the test unexpectedly passes, strict mode turns that into a failure,
    and the marker must be removed: the fix is then guarded by a normal regression test.
"""
import pytest

from api import data

pytestmark = pytest.mark.defect


def bug(bug_id: str, summary: str):
    # raises=AssertionError: only the documented wrong behaviour counts as the expected failure.
    # A crash for any other reason (timeout, bad JSON) still fails the build.
    return pytest.mark.xfail(reason=f"{bug_id}: {summary}", strict=True, raises=AssertionError)


@bug("BUG-01", "Missing required fields crash the server (500) instead of a 400 validation error")
def test_missing_required_fields_rejected_with_400(client, cleanup):
    resp = client.create({"firstname": "OnlyAName"})
    if resp.ok:
        cleanup.append(resp.json()["bookingid"])
    assert resp.status_code == 400


@bug("BUG-02", "A booking whose checkout is before its checkin is accepted")
def test_checkout_before_checkin_rejected(client, cleanup):
    payload = data.booking(bookingdates={"checkin": "2027-02-10", "checkout": "2027-02-01"})
    resp = client.create(payload)
    if resp.ok:
        cleanup.append(resp.json()["bookingid"])
    assert resp.status_code == 400


@bug("BUG-03", "A negative total price is accepted")
def test_negative_price_rejected(client, cleanup):
    resp = client.create(data.booking(totalprice=-50))
    if resp.ok:
        cleanup.append(resp.json()["bookingid"])
    assert resp.status_code == 400


@bug("BUG-04", "A non-numeric price is silently saved as null instead of being rejected")
def test_non_numeric_price_rejected(client, cleanup):
    resp = client.create(data.booking(totalprice="abc"))
    if resp.ok:
        cleanup.append(resp.json()["bookingid"])
    assert resp.status_code == 400


@bug("BUG-05", "Wrong credentials return 200 OK instead of 401 Unauthorized")
def test_wrong_password_returns_401(client, credentials):
    assert client.auth(credentials[0], "wrong-password").status_code == 401


@bug("BUG-06", "Successful delete returns 201 Created instead of 200 OK or 204 No Content")
def test_delete_returns_200_or_204(client, auth_headers):
    booking_id = client.create(data.booking()).json()["bookingid"]
    assert client.delete(booking_id, headers=auth_headers).status_code in (200, 204)


@bug("BUG-07", "Deleting an already-deleted booking returns 405 instead of 404")
def test_delete_missing_booking_returns_404(client, auth_headers):
    booking_id = client.create(data.booking()).json()["bookingid"]
    client.delete(booking_id, headers=auth_headers)
    assert client.delete(booking_id, headers=auth_headers).status_code == 404


@bug("BUG-08", "Health check /ping returns 201 Created instead of 200 OK")
def test_ping_returns_200(client):
    assert client.ping().status_code == 200


@bug("BUG-09", "Creating a booking returns 200 OK instead of 201 Created")
def test_create_returns_201(client, cleanup):
    resp = client.create(data.booking())
    cleanup.append(resp.json()["bookingid"])
    assert resp.status_code == 201
