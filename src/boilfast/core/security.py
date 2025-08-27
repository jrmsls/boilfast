"""Security headers middleware for HTTP responses."""

from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse, Response
from starlette.types import ASGIApp

from .errors import error_payload

DEFAULT_CSP = (
    "default-src 'self'; "
    "img-src 'self' data:; "
    "style-src 'self' 'unsafe-inline'; "
    "script-src 'self'; "
    "object-src 'none'; "
    "base-uri 'self'; "
    "frame-ancestors 'none'"
)


class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add common security headers and ensure JSON errors."""

    def __init__(
        self,
        app: ASGIApp,
        csp: str | None = DEFAULT_CSP,
        hsts: bool = False,
    ) -> None:
        super().__init__(app)
        self.csp = csp
        self.hsts = hsts

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        try:
            response: Response = await call_next(request)
        except Exception:  # noqa: BLE001
            # Fallback to a consistent JSON 500 even if exception handlers
            # were not registered on the app.
            return JSONResponse(
                status_code=500,
                content=error_payload(
                    "INTERNAL_SERVER_ERROR",
                    "Unexpected error",
                ),
            )

        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "DENY")
        response.headers.setdefault("Referrer-Policy", "no-referrer")
        response.headers.setdefault(
            "Permissions-Policy",
            "geolocation=(), microphone=(), camera=()",
        )

        if self.hsts:
            response.headers.setdefault(
                "Strict-Transport-Security",
                "max-age=63072000; includeSubDomains; preload",
            )

        if self.csp:
            response.headers.setdefault("Content-Security-Policy", self.csp)

        return response
