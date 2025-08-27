"""Integration test for auth + bulk + export flow."""

from fastapi.testclient import TestClient

from boilfast.main import app

client = TestClient(app)


def get_token(
    username: str = "demo",
    password: str = "demo",
    scopes: str = "orders:read orders:write",
):
    r = client.post(
        "/token",
        data={"username": username, "password": password, "scope": scopes},
        headers={"Content-Type": "application/x-www-form-urlencoded"},
    )
    assert r.status_code == 200, r.text
    return r.json()["access_token"]


def test_bulk_create_and_export_flow():
    token = get_token()

    payload = {
        "orders": [
            {
                "customer_id": "cus_A",
                "items": [{"product_id": "sku-1", "quantity": 1}],
            },
            {
                "customer_id": "cus_B",
                "items": [{"product_id": "sku-2", "quantity": 2}],
            },
        ]
    }
    headers = {"Authorization": f"Bearer {token}"}
    r = client.post("/v1/orders/bulk", json=payload, headers=headers)
    assert r.status_code == 200, r.text

    r2 = client.post("/v1/exports/orders", headers=headers)
    assert r2.status_code == 202, r2.text
    job_url = r2.headers["Location"]
    assert job_url.startswith("/v1/exports/")

    for _ in range(10):
        r3 = client.get(job_url, headers=headers)
        if r3.json()["status"] == "done":
            break
    else:
        raise AssertionError("Job did not complete")

    r4 = client.get(f"{job_url}/result", headers=headers)
    assert r4.status_code == 200
    assert "id,customer_id,status" in r4.text
