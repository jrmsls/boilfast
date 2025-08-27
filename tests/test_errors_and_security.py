"""Cover error handlers and security headers middleware."""

from fastapi import FastAPI, HTTPException
from fastapi.testclient import TestClient

from boilfast.core.errors import add_error_handlers
from boilfast.core.security import DEFAULT_CSP, SecurityHeadersMiddleware


def _app(csp=DEFAULT_CSP, hsts=False):
    app = FastAPI()
    add_error_handlers(app)
    app.add_middleware(SecurityHeadersMiddleware, csp=csp, hsts=hsts)

    @app.get("/ok")
    def ok():
        return {"ok": True}

    @app.get("/boom")
    def boom():
        raise ValueError("boom")

    @app.get("/teapot")
    def teapot():
        raise HTTPException(status_code=418, detail="short and stout")

    return app


def test_security_headers_default_and_hsts_off():
    c = TestClient(_app())
    r = c.get("/ok")
    h = r.headers
    assert h.get("X-Content-Type-Options") == "nosniff"
    assert h.get("X-Frame-Options") == "DENY"
    assert "Content-Security-Policy" in h
    assert "Strict-Transport-Security" not in h


def test_security_headers_hsts_on():
    c = TestClient(_app(hsts=True))
    r = c.get("/ok")
    assert "Strict-Transport-Security" in r.headers


def test_error_handler_500_returns_json():
    c = TestClient(_app())
    r = c.get("/boom")
    assert r.status_code == 500
    assert r.headers.get("content-type", "").startswith("application/json")
    body = r.json()
    assert isinstance(body, dict)


def test_error_handler_http_exception_passthrough():
    c = TestClient(_app())
    r = c.get("/teapot")
    assert r.status_code == 418
