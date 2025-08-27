"""Cover idempotency conflict, Location header, and 404 on get."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app

client = TestClient(app)


def _token(scopes):
    return jwt.encode({"scopes": scopes}, "test-secret", algorithm="HS256")


def test_location_header_and_404():
    headers = {
        "Authorization": f"Bearer {_token(['orders:write', 'orders:read'])}",
    }
    payload = {
        "customer_id": "c1",
        "items": [{"product_id": "sku", "quantity": 1}],
    }

    r = client.post("/v1/orders/", json=payload, headers=headers)
    assert r.status_code == 201
    assert r.headers.get("Location", "").startswith("/v1/orders/")

    # 404 on unknown id
    r2 = client.get("/v1/orders/999", headers=headers)
    assert r2.status_code == 404


def test_bulk_idempotency_conflict():
    headers = {
        "Authorization": f"Bearer {_token(['orders:write', 'orders:read'])}",
    }
    idem = {"Idempotency-Key": "BULK-1"}

    payload1 = {"orders": [{"customer_id": "A", "items": []}]}
    payload2 = {"orders": [{"customer_id": "B", "items": []}]}

    r1 = client.post(
        "/v1/orders/bulk",
        json=payload1,
        headers={**headers, **idem},
    )
    assert r1.status_code == 200

    # reuse same key with different payload -> 409
    r2 = client.post(
        "/v1/orders/bulk",
        json=payload2,
        headers={**headers, **idem},
    )
    assert r2.status_code == 409
