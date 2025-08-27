"""Global error handling helpers."""

from typing import Any

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from pydantic import ValidationError


def error_payload(
    code: str,
    message: str,
    details: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Return standard error payload."""
    err: dict[str, Any] = {"code": code, "message": message}
    if details is not None:
        err["details"] = details
    return {"error": err}


def add_error_handlers(app: FastAPI) -> None:
    """Register global exception handlers to ensure a consistent shape."""

    @app.exception_handler(ValidationError)
    async def validation_error_handler(
        _: Request,
        exc: ValidationError,
    ) -> JSONResponse:
        return JSONResponse(
            status_code=422,
            content=error_payload(
                "UNPROCESSABLE_ENTITY",
                "Invalid payload",
                {"errors": exc.errors()},
            ),
        )

    @app.exception_handler(Exception)
    async def generic_handler(_: Request, exc: Exception) -> JSONResponse:
        # Do not leak internals; logs should capture the exception detail.
        return JSONResponse(
            status_code=500,
            content=error_payload(
                "INTERNAL_SERVER_ERROR",
                "Unexpected error",
            ),
        )
