import enum
from datetime import datetime

from sqlalchemy import DateTime, Enum, String
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import UUIDPKMixin


class BusinessPlan(str, enum.Enum):
    single_user = "single_user"
    multi_vendor = "multi_vendor"


class Business(UUIDPKMixin, Base):
    __tablename__ = "businesses"

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    plan: Mapped[BusinessPlan] = mapped_column(
        Enum(BusinessPlan, native_enum=False), default=BusinessPlan.single_user, nullable=False
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=lambda: datetime.utcnow()
    )
