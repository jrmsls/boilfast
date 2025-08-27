"""Pydantic models for orders."""

from typing import Annotated

from pydantic import BaseModel, Field

Quantity = Annotated[int, Field(ge=1)]


class OrderItem(BaseModel):
    product_id: str
    quantity: Quantity = 1


class OrderCreate(BaseModel):
    customer_id: str
    items: list[OrderItem]


class BulkOrderCreate(BaseModel):
    orders: list[OrderCreate]


class Order(BaseModel):
    id: str
    customer_id: str
    items: list[OrderItem]
    status: str = Field(
        default="pending",
        examples=["pending", "shipped", "cancelled"],
    )
    # Extensible meta bag for forward-compatible additions
    meta: dict | None = None
