from sqlalchemy import String, Text, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.db.base import Base
from app.models.mixins import BusinessScopedMixin, UUIDPKMixin


class Setting(UUIDPKMixin, BusinessScopedMixin, Base):
    __tablename__ = "settings"
    __table_args__ = (UniqueConstraint("business_id", "key", name="uq_settings_business_key"),)

    key: Mapped[str] = mapped_column(String(120), nullable=False)
    value: Mapped[str | None] = mapped_column(Text, nullable=True)
