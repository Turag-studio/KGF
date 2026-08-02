"""Local dev seed data: one business, one user per Phase 1 role, a few SKUs
and orders so the scanner/dashboard/inventory pages have something to show.

Run with: python -m app.seed
"""

from datetime import datetime, timedelta

from app.core.config import get_settings
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.business import Business
from app.models.inventory import Inventory
from app.models.order import Order, OrderStatus
from app.models.product import Product
from app.models.user import User, UserRole
from app.models.vendor import Marketplace, Vendor

settings = get_settings()

DEMO_PRODUCTS = [
    {"sku": "SKU-01", "name": "Cotton Kurti - Blue", "cost_price": 180, "selling_price": 349, "stock": 40},
    {"sku": "SKU-02", "name": "Cotton Kurti - Red", "cost_price": 180, "selling_price": 349, "stock": 3},
    {"sku": "SKU-03", "name": "Printed Saree", "cost_price": 420, "selling_price": 799, "stock": 25},
    {"sku": "SKU-04", "name": "Denim Jacket", "cost_price": 650, "selling_price": 1199, "stock": 8},
]

DEMO_ORDERS = [
    {"order_id": "OD1000001", "sku": "SKU-01", "qty": 1, "amount": 349, "status": OrderStatus.pending},
    {"order_id": "OD1000002", "sku": "SKU-02", "qty": 2, "amount": 698, "status": OrderStatus.pending},
    {"order_id": "OD1000003", "sku": "SKU-03", "qty": 1, "amount": 799, "status": OrderStatus.pending},
    {"order_id": "OD1000004", "sku": "SKU-04", "qty": 1, "amount": 1199, "status": OrderStatus.packed},
]


def seed() -> None:
    db = SessionLocal()
    try:
        existing = db.query(Business).filter(Business.name == settings.seed_business_name).first()
        if existing is not None:
            print(f"Business '{settings.seed_business_name}' already exists (id={existing.id}); skipping seed.")
            return

        business = Business(name=settings.seed_business_name)
        db.add(business)
        db.flush()

        vendor = Vendor(business_id=business.id, name="Turag-Meesho", marketplace=Marketplace.meesho)
        db.add(vendor)
        db.flush()

        users = [
            User(
                business_id=business.id,
                email=settings.seed_owner_email,
                password_hash=hash_password(settings.seed_owner_password),
                role=UserRole.owner,
                name="Owner",
            ),
            User(
                business_id=business.id,
                email=settings.seed_packing_email,
                password_hash=hash_password(settings.seed_packing_password),
                role=UserRole.packing_team,
                name="Packing Team",
            ),
            User(
                business_id=business.id,
                email=settings.seed_inventory_email,
                password_hash=hash_password(settings.seed_inventory_password),
                role=UserRole.inventory_manager,
                name="Inventory Manager",
            ),
        ]
        db.add_all(users)
        db.flush()

        products_by_sku = {}
        for item in DEMO_PRODUCTS:
            product = Product(
                business_id=business.id,
                sku=item["sku"],
                name=item["name"],
                cost_price=item["cost_price"],
                selling_price=item["selling_price"],
            )
            db.add(product)
            db.flush()
            products_by_sku[item["sku"]] = product
            db.add(
                Inventory(
                    business_id=business.id,
                    product_id=product.id,
                    stock_qty=item["stock"],
                    low_stock_threshold=5,
                )
            )

        now = datetime.utcnow()
        for item in DEMO_ORDERS:
            product = products_by_sku[item["sku"]]
            db.add(
                Order(
                    business_id=business.id,
                    order_id=item["order_id"],
                    vendor_id=vendor.id,
                    product_id=product.id,
                    sku=item["sku"],
                    qty=item["qty"],
                    amount=item["amount"],
                    courier="Delhivery",
                    status=item["status"],
                    order_date=now - timedelta(hours=2),
                    scan_time=now - timedelta(hours=1) if item["status"] == OrderStatus.packed else None,
                )
            )

        db.commit()
        print(f"Seeded business '{business.name}' (id={business.id})")
        print(f"  Owner login:             {settings.seed_owner_email} / {settings.seed_owner_password}")
        print(f"  Packing team login:      {settings.seed_packing_email} / {settings.seed_packing_password}")
        print(f"  Inventory manager login: {settings.seed_inventory_email} / {settings.seed_inventory_password}")
        print("  Scan OD1000001, OD1000002 or OD1000003 in the scanner to see it work; OD1000004 is already packed (try it twice for the duplicate-scan flow).")
    finally:
        db.close()


if __name__ == "__main__":
    seed()
