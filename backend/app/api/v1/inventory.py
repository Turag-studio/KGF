from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.api.deps import require_owner_or_inventory
from app.db.session import get_db
from app.models.activity_log import ActivityLog
from app.models.inventory import Inventory
from app.models.product import Product
from app.models.user import User
from app.schemas.inventory import (
    InventoryAdjustRequest,
    InventoryAdjustResponse,
    InventoryItemOut,
    InventoryListResponse,
    PurchaseEntryRequest,
    PurchaseEntryResponse,
)

router = APIRouter(prefix="/inventory", tags=["inventory"])


def _get_product_and_inventory(db: Session, business_id: str, sku: str) -> tuple[Product, Inventory]:
    product = (
        db.query(Product)
        .filter(Product.business_id == business_id, Product.sku == sku)
        .first()
    )
    if product is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail={"success": False, "message": f"Unknown SKU {sku}", "code": "NOT_FOUND"},
        )
    inventory = (
        db.query(Inventory)
        .filter(Inventory.business_id == business_id, Inventory.product_id == product.id)
        .first()
    )
    if inventory is None:
        inventory = Inventory(business_id=business_id, product_id=product.id, stock_qty=0)
        db.add(inventory)
        db.flush()
    return product, inventory


@router.get("", response_model=InventoryListResponse)
def list_inventory(
    db: Session = Depends(get_db),
    user: User = Depends(require_owner_or_inventory),
) -> InventoryListResponse:
    rows = (
        db.query(Inventory, Product)
        .join(Product, Product.id == Inventory.product_id)
        .filter(Inventory.business_id == user.business_id)
        .all()
    )
    items = [
        InventoryItemOut(
            id=inv.id,
            product_id=product.id,
            sku=product.sku,
            product_name=product.name,
            stock_qty=inv.stock_qty,
            low_stock_threshold=inv.low_stock_threshold,
            packed_today=inv.packed_today,
            is_low_stock=inv.stock_qty <= inv.low_stock_threshold,
            updated_at=inv.updated_at,
        )
        for inv, product in rows
    ]
    return InventoryListResponse(items=items)


@router.post("/adjust", response_model=InventoryAdjustResponse)
def adjust_inventory(
    payload: InventoryAdjustRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_owner_or_inventory),
) -> InventoryAdjustResponse:
    product, inventory = _get_product_and_inventory(db, user.business_id, payload.sku)
    inventory.stock_qty = max(0, inventory.stock_qty + payload.delta)

    db.add(
        ActivityLog(
            business_id=user.business_id,
            user_id=user.id,
            action="inventory_adjust",
            detail=f"sku={payload.sku} delta={payload.delta} reason={payload.reason} new_qty={inventory.stock_qty}",
        )
    )
    db.commit()
    return InventoryAdjustResponse(sku=payload.sku, stock_qty=inventory.stock_qty)


@router.post("/purchase-entry", response_model=PurchaseEntryResponse)
def purchase_entry(
    payload: PurchaseEntryRequest,
    db: Session = Depends(get_db),
    user: User = Depends(require_owner_or_inventory),
) -> PurchaseEntryResponse:
    product, inventory = _get_product_and_inventory(db, user.business_id, payload.sku)
    inventory.stock_qty += payload.qty

    db.add(
        ActivityLog(
            business_id=user.business_id,
            user_id=user.id,
            action="inventory_purchase_entry",
            detail=f"sku={payload.sku} qty=+{payload.qty} note={payload.note or ''} new_qty={inventory.stock_qty}",
        )
    )
    db.commit()
    return PurchaseEntryResponse(sku=payload.sku, stock_qty=inventory.stock_qty)
