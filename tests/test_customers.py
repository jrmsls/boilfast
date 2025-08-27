"""Coverage for customers router: create, duplicate, 404, Location header."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app

client = TestClient(app)


def make_token(scopes: list[str]) -> str:
    return jwt.encode({"scopes": scopes}, "test-secret", algorithm="HS256")


def test_create_customer_and_get():
    token = make_token(["customers:write", "customers:read"])
    headers = {"Authorization": f"Bearer {token}"}

    payload = {"id": "cus_test_1", "email": "a@example.com", "name": "A"}

    # Create
    r = client.post("/v1/customers/", json=payload, headers=headers)
    assert r.status_code == 201, r.text
    assert r.headers.get("Location", "").endswith("/v1/customers/cus_test_1")

    # Get
    r2 = client.get("/v1/customers/cus_test_1", headers=headers)
    assert r2.status_code == 200
    body = r2.json()
    assert body["id"] == "cus_test_1"
    assert body["email"] == "a@example.com"


def test_create_customer_duplicate_conflict():
    token = make_token(["customers:write", "customers:read"])
    headers = {"Authorization": f"Bearer {token}"}

    payload = {"id": "cus_dup", "email": "dup@example.com"}

    r1 = client.post("/v1/customers/", json=payload, headers=headers)
    assert r1.status_code == 201

    r2 = client.post("/v1/customers/", json=payload, headers=headers)
    assert r2.status_code == 409
    body = r2.json()
    assert body.get("detail", {}).get("code") == "CUSTOMER_EXISTS"


def test_get_customer_404():
    token = make_token(["customers:read"])
    headers = {"Authorization": f"Bearer {token}"}

    r = client.get("/v1/customers/does-not-exist", headers=headers)
    assert r.status_code == 404
    body = r.json()
    assert body.get("detail", {}).get("code") == "CUSTOMER_NOT_FOUND"
