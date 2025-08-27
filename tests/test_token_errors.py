"""Extra coverage for token error branches."""

from fastapi.testclient import TestClient

from boilfast.main import app

client = TestClient(app)


def test_token_invalid_credentials():
    r = client.post(
        "/token",
        data={
            "username": "demo",
            "password": "wrong",
            "scope": "orders:read",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 401


def test_token_invalid_scopes():
    r = client.post(
        "/token",
        data={
            "username": "demo",
            "password": "demo",
            "scope": "orders:not-a-scope",
        },
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 400
