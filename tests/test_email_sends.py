"""Email tests using DI to inject a dummy FastMail implementation."""

from fastapi.testclient import TestClient
from fastapi_mail import FastMail, MessageSchema
from jose import jwt

from boilfast.config import get_settings
from boilfast.core.deps import get_fastmail
from boilfast.main import app


class DummyFastMail(FastMail):
    """Record-only mailer."""

    def __init__(self):
        self.sent: list[MessageSchema] = []

    async def send_message(self, message, *args, **kwargs):
        self.sent.append(message)


def _token(scopes):
    return jwt.encode({"scopes": scopes}, "test-secret", algorithm="HS256")


def test_email_on_order_create(monkeypatch):
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    get_settings.cache_clear()

    dummy = DummyFastMail()
    app.dependency_overrides[get_fastmail] = lambda: dummy
    client = TestClient(app)

    headers = {
        "Authorization": f"Bearer {_token(['orders:write', 'orders:read'])}",
    }
    payload = {
        "customer_id": "cus_X",
        "items": [{"product_id": "sku-1", "quantity": 1}],
    }
    r = client.post("/v1/orders/", json=payload, headers=headers)
    assert r.status_code == 201
    assert len(dummy.sent) >= 1
    assert "[boilfast] Order created:" in dummy.sent[0].subject

    app.dependency_overrides.pop(get_fastmail, None)


def test_email_on_export_done(monkeypatch):
    monkeypatch.setenv("EMAIL_ENABLED", "true")
    get_settings.cache_clear()

    dummy = DummyFastMail()
    app.dependency_overrides[get_fastmail] = lambda: dummy
    client = TestClient(app)

    headers = {"Authorization": f"Bearer {_token(['orders:read'])}"}
    r = client.post("/v1/exports/orders", headers=headers)
    assert r.status_code == 202
    job_url = r.headers["Location"]

    for _ in range(10):
        r2 = client.get(job_url, headers=headers)
        if r2.json()["status"] == "done":
            break
    else:
        raise AssertionError("Job did not complete")

    assert len(dummy.sent) >= 1
    assert "Export job done" in dummy.sent[0].subject

    app.dependency_overrides.pop(get_fastmail, None)
