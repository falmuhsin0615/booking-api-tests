import pytest


@pytest.mark.smoke
def test_api_is_up(client):
    assert client.ping().ok


@pytest.mark.smoke
def test_valid_credentials_return_token(client, credentials):
    resp = client.auth(*credentials)
    assert resp.status_code == 200
    token = resp.json().get("token")
    assert isinstance(token, str) and len(token) >= 10


def test_wrong_password_returns_no_token(client, credentials):
    resp = client.auth(credentials[0], "wrong-password")
    body = resp.json()
    assert "token" not in body
    assert body.get("reason") == "Bad credentials"


def test_each_login_gets_a_new_token(client, credentials):
    first = client.auth(*credentials).json()["token"]
    second = client.auth(*credentials).json()["token"]
    assert first != second
