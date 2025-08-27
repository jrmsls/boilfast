"""Shared FastAPI dependencies (email, rate limit, cache toggles)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable
from functools import wraps
from typing import Any, ParamSpec, TypeVar, cast

from fastapi import Depends
from fastapi_mail import ConnectionConfig, FastMail
from pydantic import SecretStr

from boilfast.config import get_settings

P = ParamSpec("P")
T = TypeVar("T")


def get_fastmail() -> FastMail:
    """Return FastMail configured from settings."""
    s = get_settings()
    conf = ConnectionConfig(
        MAIL_USERNAME=s.smtp_user or "",
        MAIL_PASSWORD=SecretStr(s.smtp_password or ""),
        MAIL_FROM=s.email_from,
        MAIL_PORT=s.smtp_port,
        MAIL_SERVER=s.smtp_host,
        MAIL_STARTTLS=s.smtp_starttls,
        MAIL_SSL_TLS=s.smtp_tls,
        USE_CREDENTIALS=bool(s.smtp_user),
        VALIDATE_CERTS=True,
        SUPPRESS_SEND=not s.email_enabled,
    )
    return FastMail(conf)


def rate_limit(times: int, seconds: int) -> Any:
    """Return a dependency that applies rate limiting if enabled,
    else a no-op dependency.
    """
    s = get_settings()
    if s.rate_limit_enabled:
        from fastapi_limiter.depends import RateLimiter

        return Depends(RateLimiter(times=times, seconds=seconds))

    async def _noop() -> None:
        return None

    return Depends(_noop)


def maybe_cache(
    expire: int = 60,
) -> Callable[[Callable[P, Awaitable[T]]], Callable[P, Awaitable[T]]]:
    """Return a decorator that applies cache if enabled, else passthrough."""
    s = get_settings()
    if s.cache_enabled:
        from fastapi_cache.decorator import cache

        # cast pour satisfaire mypy :
        # le décorateur fastapi-cache a un type très large
        return cast(Any, cache(expire=expire))

    def _wrap(fn: Callable[P, Awaitable[T]]) -> Callable[P, Awaitable[T]]:
        @wraps(fn)
        async def _inner(*args: P.args, **kwargs: P.kwargs) -> T:
            return await fn(*args, **kwargs)

        return _inner

    return _wrap
