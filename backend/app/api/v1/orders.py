from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_owner_or_inventory
from app.db.session import get_db
from app.models.activity_log import ActivityLog
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus
from app.models.packing_log import PackingLog, PackingResult
from app.models.scan_history import ScanHistory, ScanMode
from app.models.user import User, UserRole
from app.schemas.order import (
    OrderListResponse,
    OrderOut,
    ScanOrderRequest,
    ScanOrderResponse,
    UpdateOrderStatusRequest,
)

router = APIRouter(tags=["orders"])


@router.post("/scan-order", response_model=ScanOrderResponse)
def scan_order(
    payload: ScanOrderRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> ScanOrderResponse:
    if user.role not in (UserRole.owner, UserRole.packing_team):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"success": False, "message": "Not permitted for this role", "code": "FORBIDDEN"},
        )

    order_id = payload.order_id.strip()
    order = (
        db.query(Order)
        .filter(Order.business_id == user.business_id, Order.order_id == order_id)
        .first()
    )

    db.add(
        ScanHistory(
            business_id=user.business_id,
            raw_value=order_id,
            matched_order_id=order.order_id if order else None,
            mode=ScanMode.scan,
        )
    )

    if order is None:
        db.commit()
        return ScanOrderResponse(success=False, message="Order not found")

    if order.status == OrderStatus.packed:
        db.add(
            PackingLog(
                business_id=user.business_id,
                order_id=order.id,
                packed_by=user.id,
                result=PackingResult.duplicate,
            )
        )
        db.commit()
        return ScanOrderResponse(success=False, message="Already Packed")

    order.status = OrderStatus.packed
    order.scan_time = datetime.utcnow()

    inventory = (
        db.query(Inventory)
        .filter(Inventory.business_id == user.business_id, Inventory.product_id == order.product_id)
        .first()
    )
    if inventory is not None:
        inventory.stock_qty = max(0, inventory.stock_qty - order.qty)
        inventory.packed_today += order.qty

    db.add(
        PackingLog(
            business_id=user.business_id,
            order_id=order.id,
            packed_by=user.id,
            result=PackingResult.success,
        )
    )
    db.add(
        ActivityLog(
            business_id=user.business_id,
            user_id=user.id,
            action="scan_order",
            detail=f"Packed order {order.order_id} (sku={order.sku}, qty={order.qty})",
        )
    )
    db.commit()

    return ScanOrderResponse(success=True, status="Packed", sku=order.sku, qty=order.qty)


@router.get("/orders", response_model=OrderListResponse)
def list_orders(
    vendor: str | None = Query(default=None),
    status_filter: str | None = Query(default=None, alias="status"),
    search: str | None = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=25, ge=1, le=200),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
) -> OrderListResponse:
    query = db.query(Order).filter(Order.business_id == user.business_id)

    if user.role == UserRole.packing_team:
        packed_order_ids = select(PackingLog.order_id).where(PackingLog.packed_by == user.id)
        query = query.filter(Order.id.in_(packed_order_ids))
    elif user.role not in (UserRole.owner, UserRole.inventory_manager):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={"success": False, "message": "Not permitted for this role", "code": "FORBIDDEN"},
        )

    if vendor:
        query = query.filter(Order.vendor_id == vendor)
    if status_filter:
        query = query.filter(Order.status == status_filter)
    if search:
        like = f"%{search}%"
        query = query.filter((Order.order_id.ilike(like)) | (Order.sku.ilike(like)))

    total = query.count()
    items = (
        query.order_by(Order.last_updated.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )

    return OrderListResponse(
        total=total,
        page=page,
        page_size=page_size,
        items=[OrderOut.model_validate(o) for o in items],
    )


@router.patch("/orders/{order_id}/status")
def update_order_status(
    order_id: str,
    payload: UpdateOrderStatusRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_owner_or_inventory),
) -> dict:
    order = (
        db.query(Order)
        .filter(Order.business_id == user.business_id, Order.order_id == order_id)
        .first()
    )
    if order is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "message": "Order not found", "code": "NOT_FOUND"},
        )

    order.status = payload.status
    order.last_updated = datetime.utcnow()
    db.add(
        ActivityLog(
            business_id=user.business_id,
            user_id=user.id,
            action="update_order_status",
            detail=f"Order {order.order_id} -> {payload.status.value}",
        )
    )
    db.commit()
    return {"success": True, "order_id": order.order_id, "status": order.status.value}
