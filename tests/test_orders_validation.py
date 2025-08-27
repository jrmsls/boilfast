"""422 validation paths on orders endpoints."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app

client = TestClient(app)


def token(scope_list: list[str]) -> str:
    return jwt.encode({"scopes": scope_list}, "test-secret", algorithm="HS256")


def test_quantity_must_be_positive():
    headers = {"Authorization": f"Bearer {token(['orders:write'])}"}
    payload = {
        "customer_id": "C-VAL-1",
        "items": [{"product_id": "SKU-X", "quantity": 0}],  # invalid: ge=1
    }
    r = client.post("/v1/orders/", json=payload, headers=headers)
    assert r.status_code == 422  # Pydantic field constraint


def test_missing_required_fields():
    headers = {"Authorization": f"Bearer {token(['orders:write'])}"}
    # Missing customer_id and items -> should be 422 by FastAPI request validation
    r = client.post("/v1/orders/", json={"foo": "bar"}, headers=headers)
    assert r.status_code == 422
