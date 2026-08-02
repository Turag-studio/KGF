import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import BusinessScopedMixin, UUIDPKMixin


class PackingResult(str, enum.Enum):
    success = "success"
    duplicate = "duplicate"


class PackingLog(UUIDPKMixin, BusinessScopedMixin, Base):
    __tablename__ = "packing_logs"

    order_id: Mapped[str] = mapped_column(String(36), ForeignKey("orders.id"), nullable=False, index=True)
    packed_by: Mapped[str] = mapped_column(String(36), ForeignKey("users.id"), nullable=False, index=True)
    scan_time: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.utcnow()
    )
    result: Mapped[PackingResult] = mapped_column(Enum(PackingResult, native_enum=False), nullable=False)
