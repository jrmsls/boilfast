"""Unit tests for order endpoints (idempotency + reads)."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app

client = TestClient(app)


def make_token(scopes):
    return jwt.encode({"scopes": scopes}, "test-secret", algorithm="HS256")


def test_create_and_get_order():
    token = make_token(["orders:write", "orders:read"])
    headers = {
        "Authorization": f"Bearer {token}",
        "Idempotency-Key": "abc123",
    }

    # Create
    payload = {
        "customer_id": "cus_1",
        "items": [{"product_id": "sku-1", "quantity": 2}],
    }
    r = client.post("/v1/orders/", json=payload, headers=headers)
    assert r.status_code == 201, r.text
    order = r.json()
    assert order["id"] == "1"

    # Idempotent retry
    r2 = client.post("/v1/orders/", json=payload, headers=headers)
    assert r2.status_code == 201
    assert r2.json()["id"] == "1"

    # Get
    token_read = make_token(["orders:read"])
    r3 = client.get(
        "/v1/orders/1",
        headers={"Authorization": f"Bearer {token_read}"},
    )
    assert r3.status_code == 200
    assert r3.json()["customer_id"] == "cus_1"


def test_list_orders_pagination():
    token = make_token(["orders:read"])
    r = client.get(
        "/v1/orders?page=1&size=10",
        headers={"Authorization": f"Bearer {token}"},
    )
    assert r.status_code == 200
    body = r.json()
    assert "items" in body and isinstance(body["items"], list)
