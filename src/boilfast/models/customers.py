from pydantic import BaseModel, EmailStr, Field


class Customer(BaseModel):
    id: str = Field(..., description="Customer ID")
    email: EmailStr | None = None
    name: str | None = None
    meta: dict | None = None
