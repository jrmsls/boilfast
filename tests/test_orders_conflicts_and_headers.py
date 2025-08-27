"""Extra coverage for orders: idempotency conflict on single create + ETag."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app

client = TestClient(app)


def make_token(scopes: list[str]) -> str:
    return jwt.encode({"scopes": scopes}, "test-secret", algorithm="HS256")


def test_single_order_idempotency_conflict():
    token = make_token(["orders:write"])
    headers = {
        "Authorization": f"Bearer {token}",
        "Idempotency-Key": "KEY-1",
    }

    payload1 = {
        "customer_id": "C100",
        "items": [{"product_id": "SKU-1", "quantity": 1}],
    }
    payload2 = {
        "customer_id": "C100",
        "items": [{"product_id": "SKU-1", "quantity": 2}],
    }

    r1 = client.post("/v1/orders/", json=payload1, headers=headers)
    assert r1.status_code == 201, r1.text

    # Reuse same key with a different payload -> 409
    r2 = client.post("/v1/orders/", json=payload2, headers=headers)
    assert r2.status_code == 409
    body = r2.json()
    assert body.get("detail", {}).get("code") == "IDEMPOTENCY_CONFLICT"


def test_get_order_has_weak_etag():
    token_w = make_token(["orders:write", "orders:read"])
    headers_w = {"Authorization": f"Bearer {token_w}"}
    payload = {
        "customer_id": "C200",
        "items": [{"product_id": "SKU-2", "quantity": 1}],
    }
    r_create = client.post("/v1/orders/", json=payload, headers=headers_w)
    assert r_create.status_code == 201
    order_id = r_create.json()["id"]

    token_r = make_token(["orders:read"])
    headers_r = {"Authorization": f"Bearer {token_r}"}
    r_get = client.get(f"/v1/orders/{order_id}", headers=headers_r)
    assert r_get.status_code == 200
    etag = r_get.headers.get("ETag")
    assert etag and etag.startswith('W/"order-')
