"""Hit startup branches that initialize Redis-backed features.

We enable flags to exercise the try/except in main._init_redis_features.
No Redis server is required; any errors should be swallowed and logged.
"""

import importlib

from fastapi.testclient import TestClient

from boilfast.config import get_settings


def test_startup_with_redis_features_enabled(monkeypatch):
    # Enable both features to visit those code paths
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    monkeypatch.setenv("CACHE_ENABLED", "true")
    get_settings.cache_clear()

    import boilfast.main as main  # noqa: F401

    importlib.reload(main)

    # Using TestClient triggers startup/shutdown events
    c = TestClient(main.app)
    r = c.get("/health")
    assert r.status_code == 200
    assert "version" in r.json()

    # Restore defaults for other tests
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    monkeypatch.setenv("CACHE_ENABLED", "false")
    get_settings.cache_clear()
    importlib.reload(main)
