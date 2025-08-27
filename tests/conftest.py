"""Test bootstrap: ensure clean env, settings, and in-memory stores."""

import os

import pytest

from boilfast.config import get_settings

# Defaults at import time (before app import)
os.environ.setdefault("DEBUG", "true")
os.environ.setdefault("JWT_SECRET", "test-secret")
os.environ.setdefault("EMAIL_ENABLED", "false")
os.environ.setdefault("RATE_LIMIT_ENABLED", "false")
os.environ.setdefault("CACHE_ENABLED", "false")
os.environ.setdefault("TRUSTED_HOSTS", "localhost,127.0.0.1,testserver")
get_settings.cache_clear()


@pytest.fixture(autouse=True)
def _reset_env_settings_and_state(monkeypatch):
    # Env per-test
    monkeypatch.setenv("DEBUG", "true")
    monkeypatch.setenv("JWT_SECRET", "test-secret")
    monkeypatch.setenv("EMAIL_ENABLED", "false")
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    monkeypatch.setenv("CACHE_ENABLED", "false")
    monkeypatch.setenv("TRUSTED_HOSTS", "localhost,127.0.0.1,testserver")

    # Reset settings cache
    get_settings.cache_clear()

    # Reset in-memory stores
    try:
        from boilfast.routers import exports, orders

        orders.ORDERS.clear()
        orders.IDEMPOTENCY_STORE.clear()
        exports.JOBS.clear()
        exports.RESULTS.clear()
    except Exception:
        pass

    yield

    try:
        from boilfast.routers import exports, orders

        orders.ORDERS.clear()
        orders.IDEMPOTENCY_STORE.clear()
        exports.JOBS.clear()
        exports.RESULTS.clear()
    except Exception:
        pass
