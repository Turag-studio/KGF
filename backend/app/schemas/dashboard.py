from datetime import datetime

from pydantic import BaseModel


class DashboardSummary(BaseModel):
    success: bool = True
    todays_orders: int
    packed_orders: int
    duplicate_scans: int
    low_stock_count: int
    pending_orders: int
    revenue_today: float


class LowStockItem(BaseModel):
    sku: str
    product_name: str
    stock_qty: int
    low_stock_threshold: int


class ActivityItem(BaseModel):
    id: str
    action: str
    detail: str | None
    user_name: str | None
    created_at: datetime


class DashboardSummaryDetailed(DashboardSummary):
    low_stock_items: list[LowStockItem]
    recent_activity: list[ActivityItem]


class ChartPoint(BaseModel):
    date: str
    orders: int
    packed: int
    revenue: float


class DashboardChartsResponse(BaseModel):
    success: bool = True
    range: str
    points: list[ChartPoint]
