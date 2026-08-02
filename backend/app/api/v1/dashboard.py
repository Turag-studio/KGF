from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.api.deps import require_owner
from app.db.session import get_db
from app.models.activity_log import ActivityLog
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus
from app.models.packing_log import PackingLog, PackingResult
from app.models.product import Product
from app.models.user import User
from app.schemas.dashboard import (
    ActivityItem,
    ChartPoint,
    DashboardChartsResponse,
    DashboardSummaryDetailed,
    LowStockItem,
)

router = APIRouter(prefix="/dashboard", tags=["dashboard"])


def _day_bounds(day: datetime) -> tuple[datetime, datetime]:
    start = datetime(day.year, day.month, day.day)
    return start, start + timedelta(days=1)


@router.get("/summary", response_model=DashboardSummaryDetailed)
def dashboard_summary(
    db: Session = Depends(get_db),
    user: User = Depends(require_owner),
) -> DashboardSummaryDetailed:
    today_start, today_end = _day_bounds(datetime.utcnow())

    todays_orders = (
        db.query(func.count(Order.id))
        .filter(
            Order.business_id == user.business_id,
            Order.order_date >= today_start,
            Order.order_date < today_end,
        )
        .scalar()
        or 0
    )

    packed_orders = (
        db.query(func.count(PackingLog.id))
        .filter(
            PackingLog.business_id == user.business_id,
            PackingLog.result == PackingResult.success,
            PackingLog.scan_time >= today_start,
            PackingLog.scan_time < today_end,
        )
        .scalar()
        or 0
    )

    duplicate_scans = (
        db.query(func.count(PackingLog.id))
        .filter(
            PackingLog.business_id == user.business_id,
            PackingLog.result == PackingResult.duplicate,
            PackingLog.scan_time >= today_start,
            PackingLog.scan_time < today_end,
        )
        .scalar()
        or 0
    )

    pending_orders = (
        db.query(func.count(Order.id))
        .filter(Order.business_id == user.business_id, Order.status == OrderStatus.pending)
        .scalar()
        or 0
    )

    low_stock_rows = (
        db.query(Inventory, Product)
        .join(Product, Product.id == Inventory.product_id)
        .filter(
            Inventory.business_id == user.business_id,
            Inventory.stock_qty <= Inventory.low_stock_threshold,
        )
        .all()
    )
    low_stock_items = [
        LowStockItem(
            sku=product.sku,
            product_name=product.name,
            stock_qty=inv.stock_qty,
            low_stock_threshold=inv.low_stock_threshold,
        )
        for inv, product in low_stock_rows
    ]

    revenue_today = (
        db.query(func.coalesce(func.sum(Order.amount), 0))
        .filter(
            Order.business_id == user.business_id,
            Order.status == OrderStatus.packed,
            Order.scan_time >= today_start,
            Order.scan_time < today_end,
        )
        .scalar()
        or 0
    )

    recent_activity_rows = (
        db.query(ActivityLog, User)
        .outerjoin(User, User.id == ActivityLog.user_id)
        .filter(ActivityLog.business_id == user.business_id)
        .order_by(ActivityLog.created_at.desc())
        .limit(20)
        .all()
    )
    recent_activity = [
        ActivityItem(
            id=log.id,
            action=log.action,
            detail=log.detail,
            user_name=actor.name if actor else None,
            created_at=log.created_at,
        )
        for log, actor in recent_activity_rows
    ]

    return DashboardSummaryDetailed(
        todays_orders=todays_orders,
        packed_orders=packed_orders,
        duplicate_scans=duplicate_scans,
        low_stock_count=len(low_stock_items),
        pending_orders=pending_orders,
        revenue_today=float(revenue_today),
        low_stock_items=low_stock_items,
        recent_activity=recent_activity,
    )


@router.get("/charts", response_model=DashboardChartsResponse)
def dashboard_charts(
    range: str = Query(default="7d", pattern="^(7d|30d|90d)$"),
    db: Session = Depends(get_db),
    user: User = Depends(require_owner),
) -> DashboardChartsResponse:
    days = {"7d": 7, "30d": 30, "90d": 90}[range]
    today = datetime.utcnow().date()
    points: list[ChartPoint] = []

    for offset in range_days(days):
        day = today - timedelta(days=offset)
        start = datetime(day.year, day.month, day.day)
        end = start + timedelta(days=1)

        orders_count = (
            db.query(func.count(Order.id))
            .filter(
                Order.business_id == user.business_id,
                Order.order_date >= start,
                Order.order_date < end,
            )
            .scalar()
            or 0
        )
        packed_count = (
            db.query(func.count(PackingLog.id))
            .filter(
                PackingLog.business_id == user.business_id,
                PackingLog.result == PackingResult.success,
                PackingLog.scan_time >= start,
                PackingLog.scan_time < end,
            )
            .scalar()
            or 0
        )
        revenue = (
            db.query(func.coalesce(func.sum(Order.amount), 0))
            .filter(
                Order.business_id == user.business_id,
                Order.status == OrderStatus.packed,
                Order.scan_time >= start,
                Order.scan_time < end,
            )
            .scalar()
            or 0
        )
        points.append(
            ChartPoint(date=day.isoformat(), orders=orders_count, packed=packed_count, revenue=float(revenue))
        )

    return DashboardChartsResponse(range=range, points=points)


def range_days(days: int):
    return range(days - 1, -1, -1)
