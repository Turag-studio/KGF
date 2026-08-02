import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import BusinessScopedMixin, UUIDPKMixin


class Marketplace(str, enum.Enum):
    meesho = "meesho"
    amazon = "amazon"
    flipkart = "flipkart"
    direct = "direct"


class Vendor(UUIDPKMixin, BusinessScopedMixin, Base):
    __tablename__ = "vendors"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    marketplace: Mapped[Marketplace] = mapped_column(Enum(Marketplace, native_enum=False), nullable=False)
    contact_info: Mapped[str | None] = mapped_column(String(255), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.utcnow()
    )
