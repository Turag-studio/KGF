import uuid

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column


def new_uuid() -> str:
    return str(uuid.uuid4())


class UUIDPKMixin:
    id: Mapped[str] = mapped_column(String(36), primary_key=True, default=new_uuid)


class BusinessScopedMixin:
    business_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("businesses.id"), index=True, nullable=False
    )
