import enum
from datetime import datetime
from decimal import Decimal

from sqlalchemy import DateTime, Enum, ForeignKey, Integer, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import BusinessScopedMixin, UUIDPKMixin


class OrderStatus(str, enum.Enum):
    pending = "pending"
    packed = "packed"
    duplicate = "duplicate"
    dispatched = "dispatched"
    delivered = "delivered"
    rto = "rto"
    cancelled = "cancelled"
    return_ = "return"


class Order(UUIDPKMixin, BusinessScopedMixin, Base):
    __tablename__ = "orders"
    __table_args__ = (UniqueConstraint("business_id", "order_id", name="uq_orders_business_order_id"),)

    order_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    vendor_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("vendors.id"), nullable=True)
    product_id: Mapped[str | None] = mapped_column(String(36), ForeignKey("products.id"), nullable=True)
    sku: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    qty: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    amount: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    courier: Mapped[str | None] = mapped_column(String(120), nullable=True)
    status: Mapped[OrderStatus] = mapped_column(
        Enum(OrderStatus, native_enum=False), default=OrderStatus.pending, nullable=False, index=True
    )
    state: Mapped[str | None] = mapped_column(String(120), nullable=True)
    awb: Mapped[str | None] = mapped_column(String(120), nullable=True)
    order_date: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    scan_time: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
    last_updated: Mapped[datetime] = mapped_column(
        DateTime,
        default=lambda: datetime.utcnow(),
        onupdate=lambda: datetime.utcnow(),
    )
