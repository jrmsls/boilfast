"""Customer endpoints (simple in-memory demo)."""

from fastapi import APIRouter, Depends, HTTPException, Response, status

from boilfast.config import get_settings
from boilfast.core.auth import require_scopes
from boilfast.models.customers import Customer

router = APIRouter()
claims_read = require_scopes({"customers:read"})
claims_write = require_scopes({"customers:write"})

CUSTOMERS: dict[str, Customer] = {}


def _maybe_headers(response: Response) -> None:
    s = get_settings()
    if s.enable_deprecation_headers:
        response.headers.setdefault("Deprecation", "true")
        response.headers.setdefault("Sunset", "Wed, 01 Oct 2025 00:00:00 GMT")
        response.headers.setdefault(
            "Link",
            f'<{s.deprecation_docs_url}>; rel="deprecation"; type="text/html"',
        )


@router.post(
    "/",
    response_model=Customer,
    status_code=status.HTTP_201_CREATED,
)
async def create_customer(
    payload: Customer,
    response: Response,
    _: dict = Depends(claims_write),
) -> Customer:
    if payload.id in CUSTOMERS:
        raise HTTPException(
            status_code=409,
            detail={
                "code": "CUSTOMER_EXISTS",
                "message": "Customer already exists",
            },
        )
    CUSTOMERS[payload.id] = payload
    response.headers["Location"] = f"/v1/customers/{payload.id}"
    _maybe_headers(response)
    return payload


@router.get("/{customer_id}", response_model=Customer)
async def get_customer(
    customer_id: str,
    response: Response,
    _: dict = Depends(claims_read),
) -> Customer:
    c = CUSTOMERS.get(customer_id)
    if not c:
        raise HTTPException(
            status_code=404,
            detail={
                "code": "CUSTOMER_NOT_FOUND",
                "message": "Customer not found",
            },
        )
    _maybe_headers(response)
    return c
