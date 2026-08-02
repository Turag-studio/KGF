import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import BusinessScopedMixin, UUIDPKMixin


class ScanMode(str, enum.Enum):
    scan = "scan"
    type = "type"


class ScanHistory(UUIDPKMixin, BusinessScopedMixin, Base):
    __tablename__ = "scan_history"

    raw_value: Mapped[str] = mapped_column(String(255), nullable=False)
    matched_order_id: Mapped[str | None] = mapped_column(String(64), nullable=True)
    device_note: Mapped[str | None] = mapped_column(String(255), nullable=True)
    mode: Mapped[ScanMode] = mapped_column(Enum(ScanMode, native_enum=False), nullable=False)
    timestamp: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.utcnow(), index=True
    )
