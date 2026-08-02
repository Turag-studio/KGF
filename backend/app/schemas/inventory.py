from datetime import datetime

from pydantic import BaseModel, Field


class InventoryItemOut(BaseModel):
    id: str
    product_id: str
    sku: str
    product_name: str
    stock_qty: int
    low_stock_threshold: int
    packed_today: int
    is_low_stock: bool
    updated_at: datetime


class InventoryListResponse(BaseModel):
    success: bool = True
    items: list[InventoryItemOut]


class InventoryAdjustRequest(BaseModel):
    sku: str
    delta: int
    reason: str


class InventoryAdjustResponse(BaseModel):
    success: bool = True
    sku: str
    stock_qty: int


class PurchaseEntryRequest(BaseModel):
    sku: str
    qty: int = Field(gt=0)
    note: str | None = None


class PurchaseEntryResponse(BaseModel):
    success: bool = True
    sku: str
    stock_qty: int
