"""Background sync of orders/inventory/packing_logs to the Google Sheets Apps Script Web App.

SQLite stays the system of record; this only pushes recently-changed rows for
reporting/backup. Failures are logged to activity_logs and retried next interval —
sync never blocks or fails a request on the live app.
"""

from datetime import datetime, timedelta

import httpx
from sqlalchemy.orm import Session

from app.core.config import get_settings
from app.models.activity_log import ActivityLog
from app.models.inventory import Inventory
from app.models.order import Order
from app.models.packing_log import PackingLog
from app.models.product import Product
from app.models.user import User

settings = get_settings()


def _serialize_orders(db: Session, business_id: str, since: datetime) -> list[dict]:
    rows = db.query(Order).filter(Order.business_id == business_id, Order.last_updated >= since).all()
    return [
        {
            "orderId": o.order_id,
            "sku": o.sku,
            "qty": o.qty,
            "amount": float(o.amount) if o.amount is not None else None,
            "state": o.state,
            "status": o.status.value,
            "awb": o.awb,
            "orderDate": o.order_date.isoformat() if o.order_date else None,
            "lastUpdated": o.last_updated.isoformat(),
        }
        for o in rows
    ]


def _serialize_inventory(db: Session, business_id: str) -> list[dict]:
    rows = (
        db.query(Inventory, Product)
        .join(Product, Product.id == Inventory.product_id)
        .filter(Inventory.business_id == business_id)
        .all()
    )
    return [
        {
            "sku": product.sku,
            "productName": product.name,
            "stockQty": inv.stock_qty,
            "lowStockThreshold": inv.low_stock_threshold,
            "packedToday": inv.packed_today,
            "updatedAt": inv.updated_at.isoformat(),
        }
        for inv, product in rows
    ]


def _serialize_packing_logs(db: Session, business_id: str, since: datetime) -> list[dict]:
    rows = (
        db.query(PackingLog, Order, User)
        .join(Order, Order.id == PackingLog.order_id)
        .outerjoin(User, User.id == PackingLog.packed_by)
        .filter(PackingLog.business_id == business_id, PackingLog.scan_time >= since)
        .all()
    )
    return [
        {
            "orderId": order.order_id,
            "packedBy": packer.name if packer else None,
            "result": log.result.value,
            "scanTime": log.scan_time.isoformat(),
        }
        for log, order, packer in rows
    ]


def sync_business(db: Session, business_id: str) -> None:
    if not settings.google_sheets_sync_enabled or not settings.google_sheets_webapp_url:
        return

    since = datetime.utcnow() - timedelta(minutes=settings.google_sheets_sync_interval_minutes * 3)
    payload = {
        "action": "sync_batch",
        "businessId": business_id,
        "orders": _serialize_orders(db, business_id, since),
        "inventory": _serialize_inventory(db, business_id),
        "packingLogs": _serialize_packing_logs(db, business_id, since),
    }

    try:
        response = httpx.post(settings.google_sheets_webapp_url, json=payload, timeout=15.0)
        response.raise_for_status()
        result = response.json()
        if not result.get("ok", False):
            raise RuntimeError(result.get("error", "unknown Apps Script error"))
    except Exception as exc:  # noqa: BLE001 - sync must never raise into the caller
        db.add(
            ActivityLog(
                business_id=business_id,
                action="sheets_sync_failed",
                detail=str(exc),
            )
        )
        db.commit()
