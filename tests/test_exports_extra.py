"""Extra coverage for exports router: 404 job, 409 result-not-ready."""

from fastapi.testclient import TestClient
from jose import jwt

from boilfast.main import app
from boilfast.routers import exports as exports_mod


def token_read() -> str:
    return jwt.encode(
        {"scopes": ["orders:read"]}, "test-secret", algorithm="HS256"
    )


def test_get_unknown_job_404():
    client = TestClient(app)
    headers = {"Authorization": f"Bearer {token_read()}"}
    r = client.get("/v1/exports/999", headers=headers)
    assert r.status_code == 404
    body = r.json()
    assert body.get("detail", {}).get("code") == "JOB_NOT_FOUND"


def test_get_result_409_when_not_ready_yet(monkeypatch):
    """Force the background task to not complete so the result stays 409."""

    # Monkeypatch the background task to keep status 'queued'
    async def _stub_complete(job_id: str, fm=None) -> None:  # noqa: ARG001
        # Do nothing: leave JOBS[job_id].status as 'queued'
        return None

    monkeypatch.setattr(exports_mod, "_complete_job", _stub_complete)

    client = TestClient(app)
    headers = {"Authorization": f"Bearer {token_read()}"}

    # Start an export job (will schedule our stubbed background task)
    r = client.post("/v1/exports/orders", headers=headers)
    assert r.status_code == 202
    job_url = r.headers["Location"]

    # Result should not be ready because the task is stubbed
    r2 = client.get(f"{job_url}/result", headers=headers)
    assert r2.status_code == 409
    body = r2.json()
    assert body.get("detail", {}).get("code") == "JOB_NOT_READY"
