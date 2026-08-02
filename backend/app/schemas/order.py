from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel

from app.models.order import OrderStatus


class ScanOrderRequest(BaseModel):
    order_id: str


class ScanOrderResponse(BaseModel):
    success: bool
    status: str | None = None
    sku: str | None = None
    qty: int | None = None
    message: str | None = None


class OrderOut(BaseModel):
    id: str
    order_id: str
    vendor_id: str | None
    sku: str
    qty: int
    amount: Decimal | None
    courier: str | None
    status: OrderStatus
    state: str | None
    awb: str | None
    order_date: datetime | None
    scan_time: datetime | None
    last_updated: datetime

    model_config = {"from_attributes": True}


class OrderListResponse(BaseModel):
    success: bool = True
    total: int
    page: int
    page_size: int
    items: list[OrderOut]


class UpdateOrderStatusRequest(BaseModel):
    status: OrderStatus
