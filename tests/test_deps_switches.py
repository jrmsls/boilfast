"""Exercise deps branches: get_fastmail, rate_limit, maybe_cache."""

from fastapi.params import Depends as DependsParam
from fastapi_limiter.depends import RateLimiter

from boilfast.config import get_settings
from boilfast.core import deps


def test_get_fastmail_disabled(monkeypatch):
    monkeypatch.setenv("EMAIL_ENABLED", "false")
    get_settings.cache_clear()
    fm = deps.get_fastmail()
    # Should return a FastMail instance even if disabled (it won't send)
    assert fm is not None


def test_rate_limit_toggle(monkeypatch):
    # Disabled: returns a FastAPI Depends wrapping a no-op dependency
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "false")
    get_settings.cache_clear()
    dep_off = deps.rate_limit(times=1, seconds=1)
    assert isinstance(dep_off, DependsParam)
    assert callable(dep_off.dependency)

    # Enabled: returns a FastAPI Depends wrapping RateLimiter
    monkeypatch.setenv("RATE_LIMIT_ENABLED", "true")
    get_settings.cache_clear()
    dep_on = deps.rate_limit(times=1, seconds=1)
    assert isinstance(dep_on, DependsParam)
    assert isinstance(dep_on.dependency, RateLimiter)


def test_maybe_cache_toggle(monkeypatch):
    monkeypatch.setenv("CACHE_ENABLED", "false")
    get_settings.cache_clear()

    @deps.maybe_cache(expire=1)
    async def f1():
        return 1

    assert callable(f1)

    monkeypatch.setenv("CACHE_ENABLED", "true")
    get_settings.cache_clear()

    @deps.maybe_cache(expire=1)
    async def f2():
        return 2

    assert callable(f2)
