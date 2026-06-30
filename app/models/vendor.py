from __future__ import annotations

import uuid
from decimal import Decimal
from typing import TYPE_CHECKING

from sqlalchemy import Integer, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.service_ticket import ServiceTicket


class Vendor(Base, TimestampMixin):
    __tablename__ = "vendors"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    document: Mapped[str] = mapped_column(
        String(20), unique=True, nullable=False, index=True
    )
    sla_limit_hours: Mapped[int] = mapped_column(Integer, nullable=False)
    service_rate: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)

    tickets: Mapped[list[ServiceTicket]] = relationship(back_populates="vendor")
