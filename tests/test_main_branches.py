"""Reload main module under different env to cover branch paths."""

import importlib

from boilfast.config import get_settings


def test_main_with_cors_and_trusted_hosts(monkeypatch):
    # First load with CORS enabled and DEBUG false for TrustedHost
    monkeypatch.setenv("CORS_ALLOW_ALL", "true")
    monkeypatch.setenv("DEBUG", "false")
    monkeypatch.setenv("TRUSTED_HOSTS", "testserver,localhost,127.0.0.1")
    get_settings.cache_clear()

    import boilfast.main as main  # noqa: F401

    importlib.reload(main)  # re-run module-level app creation

    # Then restore default debug true to not impact other tests
    monkeypatch.setenv("CORS_ALLOW_ALL", "false")
    monkeypatch.setenv("DEBUG", "true")
    get_settings.cache_clear()
    importlib.reload(main)
