"""FastAPI application entrypoint for boilfast (prod-clean)."""

import logging

from asgi_correlation_id import CorrelationIdMiddleware
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi_pagination import add_pagination
from prometheus_fastapi_instrumentator import Instrumentator
from starlette.middleware.gzip import GZipMiddleware
from starlette.middleware.trustedhost import TrustedHostMiddleware

from boilfast.config import get_settings
from boilfast.core.errors import add_error_handlers
from boilfast.core.logging import configure_logging
from boilfast.core.security import DEFAULT_CSP, SecurityHeadersMiddleware
from boilfast.routers import customers, exports, orders, token

configure_logging()
logger = logging.getLogger(__name__)

settings = get_settings()

# Basic secret strength check to avoid Bandit B105 false positives.
if not settings.debug and len(settings.jwt_secret) < 10:
    raise RuntimeError(
        "Unsafe JWT secret (too short). Set JWT_SECRET to a strong value.",
    )

app = FastAPI(
    title=settings.app_name,
    version=settings.version,
    description=(
        "boilfast: clean REST, security, errors, pagination, idempotency, "
        "OpenAPI, CI."
    ),
)

# --- Middlewares ---
app.add_middleware(GZipMiddleware)
app.add_middleware(CorrelationIdMiddleware, header_name="X-Request-ID")
app.add_middleware(SecurityHeadersMiddleware, csp=DEFAULT_CSP, hsts=False)

if not settings.debug:
    allowed_hosts = [
        h.strip() for h in settings.trusted_hosts.split(",") if h.strip()
    ]
    app.add_middleware(TrustedHostMiddleware, allowed_hosts=allowed_hosts)

if settings.cors_allow_all:
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
# -------------------

# Routers
app.include_router(token.router, tags=["auth"])
app.include_router(
    orders.router,
    prefix="/v1/orders",
    tags=["orders"],
)
app.include_router(
    customers.router,
    prefix="/v1/customers",
    tags=["customers"],
)
app.include_router(
    exports.router,
    prefix="/v1/exports",
    tags=["exports"],
)

add_error_handlers(app)
add_pagination(app)


@app.on_event("startup")
async def _metrics() -> None:
    Instrumentator().instrument(app).expose(
        app,
        endpoint="/metrics",
        include_in_schema=False,
    )


@app.on_event("startup")
async def _init_redis_features() -> None:
    try:
        import redis.asyncio as redis

        if settings.rate_limit_enabled:
            from fastapi_limiter import FastAPILimiter

            r = redis.from_url(
                settings.redis_dsn,
                encoding="utf-8",
                decode_responses=True,
            )
            await FastAPILimiter.init(r)
            logger.info("Rate limiter initialized.")

        if settings.cache_enabled:
            from fastapi_cache import FastAPICache
            from fastapi_cache.backends.redis import RedisBackend

            r2 = redis.from_url(
                settings.redis_dsn,
                encoding="utf-8",
                decode_responses=True,
            )
            FastAPICache.init(RedisBackend(r2), prefix="boilfast-cache")
            logger.info("Cache initialized.")
    except Exception as exc:  # noqa: BLE001
        logger.warning("Redis features not initialized: %s", exc)


@app.get("/health", tags=["meta"])
def health() -> dict[str, str]:
    """Lightweight health endpoint."""
    return {"status": "ok", "version": settings.version}
