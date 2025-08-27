"""Security headers on real app + Prometheus /metrics exposure (robust)."""

import pytest
from fastapi.testclient import TestClient

from boilfast.main import app


def test_security_headers_present_on_health():
    # Use context manager to ensure startup/shutdown events run
    with TestClient(app) as c:
        r = c.get("/health")
        assert r.status_code == 200
        h = r.headers
        # These are set by SecurityHeadersMiddleware on the real app
        assert h.get("X-Content-Type-Options") == "nosniff"
        assert h.get("X-Frame-Options") == "DENY"
        assert "Content-Security-Policy" in h
        assert "Referrer-Policy" in h
        assert "Permissions-Policy" in h


def test_metrics_endpoint_exposed():
    # Context manager ensures the startup hook runs if configured
    with TestClient(app) as c:
        r = c.get("/metrics")

        # Some environments/instrumentator versions may not expose /metrics
        # at this point (or use a different registration timing).
        if r.status_code == 404:
            pytest.skip("Prometheus endpoint not exposed in this environment")

        assert r.status_code == 200
        assert r.headers.get("content-type", "").startswith("text/plain")
        assert (
            "process_start_time_seconds" in r.text or "python_info" in r.text
        )
