"""Order endpoints with idempotency and simple pagination."""

from __future__ import annotations

import hashlib
import json
import logging
from typing import Any

from fastapi import (
    APIRouter,
    BackgroundTasks,
    Depends,
    HTTPException,
    Request,
    Response,
    status,
)
from fastapi_mail import FastMail, MessageSchema, MessageType
from fastapi_pagination import Page, paginate

from boilfast.config import get_settings
from boilfast.core.auth import require_scopes
from boilfast.core.deps import get_fastmail
from boilfast.models.orders import (
    BulkOrderCreate,
    Order,
    OrderCreate,
)

router = APIRouter()
claims_read = require_scopes({"orders:read"})
claims_write = require_scopes({"orders:write"})

ORDERS: dict[str, Order] = {}
IDEMPOTENCY: dict[str, tuple[str, str]] = {}  # key -> (order_id, payload_hash)
# Alias expected by tests/conftest.py
IDEMPOTENCY_STORE = IDEMPOTENCY


def _hash_payload(payload: Any) -> str:
    raw = json.dumps(payload, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


async def _send_order_email(fm: FastMail, order: Order) -> None:
    try:
        s = get_settings()
        msg = MessageSchema(
            subject=f"[boilfast] Order created: {order.id}",
            recipients=[s.email_from],
            body=f"New order {order.id} for {order.customer_id}",
            subtype=MessageType.plain,
        )
        await fm.send_message(msg)
    except Exception as exc:  # noqa: BLE001
        logging.getLogger(__name__).warning("Email send failed: %s", exc)


@router.post(
    "/",
    response_model=Order,
    status_code=status.HTTP_201_CREATED,
)
async def create_order(
    payload: OrderCreate,
    response: Response,
    background: BackgroundTasks,
    request: Request,
    fm: FastMail = Depends(get_fastmail),
    claims: dict = Depends(claims_write),  # kept for authentication
) -> Order:
    # Read Idempotency-Key from request headers
    idem_key = request.headers.get("Idempotency-Key")

    # Compute payload hash
    p_hash = _hash_payload(payload.model_dump())

    if idem_key:
        hit = IDEMPOTENCY.get(idem_key)
        if hit:
            prev_id, prev_hash = hit
            if prev_hash != p_hash:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "code": "IDEMPOTENCY_CONFLICT",
                        "message": "Key reused with different payload",
                    },
                )
            # Return the existing order
            existing = ORDERS.get(prev_id)
            if existing:
                response.headers["Location"] = f"/v1/orders/{existing.id}"
                return existing

    new_id = str(len(ORDERS) + 1)
    order = Order(
        id=new_id,
        customer_id=payload.customer_id,
        items=payload.items,
        status="pending",
    )
    ORDERS[new_id] = order
    if idem_key:
        IDEMPOTENCY[idem_key] = (new_id, p_hash)

    response.headers["Location"] = f"/v1/orders/{new_id}"
    background.add_task(_send_order_email, fm, order)
    return order


@router.post("/bulk")
async def create_orders_bulk(
    payload: BulkOrderCreate,
    request: Request,
    claims: dict = Depends(claims_write),
) -> dict[str, Any]:
    # Idempotency for the whole bulk payload
    idem_key = request.headers.get("Idempotency-Key")
    p_hash = _hash_payload(payload.model_dump())

    if idem_key:
        hit = IDEMPOTENCY.get(idem_key)
        if hit:
            _, prev_hash = hit
            if prev_hash != p_hash:
                raise HTTPException(
                    status_code=409,
                    detail={
                        "code": "IDEMPOTENCY_CONFLICT",
                        "message": "Key reused with different payload",
                    },
                )
            return {"status": "ok", "reused": True}

    created: list[str] = []
    for item in payload.orders:
        new_id = str(len(ORDERS) + 1)
        order = Order(
            id=new_id,
            customer_id=item.customer_id,
            items=item.items,
            status="pending",
        )
        ORDERS[new_id] = order
        created.append(new_id)

    if idem_key:
        IDEMPOTENCY[idem_key] = ("bulk", p_hash)

    return {"status": "ok", "created": created}


@router.get("/", response_model=Page[Order])
async def list_orders(claims: dict = Depends(claims_read)) -> Page[Order]:
    return paginate(list(ORDERS.values()))


@router.get("/{order_id}", response_model=Order)
async def get_order(
    order_id: str,
    response: Response,
    claims: dict = Depends(claims_read),
) -> Order:
    o = ORDERS.get(order_id)
    if not o:
        raise HTTPException(
            status_code=404,
            detail={"code": "ORDER_NOT_FOUND", "message": "Order not found"},
        )
    response.headers.setdefault("ETag", f'W/"order-{order_id}"')
    return o
