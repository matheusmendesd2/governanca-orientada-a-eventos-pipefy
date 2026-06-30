from __future__ import annotations

import uuid
from datetime import datetime
from typing import TYPE_CHECKING

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.financial_classification import FinancialClassification
    from app.models.sla_metric import SLAMetric
    from app.models.vendor import Vendor


class ServiceTicket(Base, TimestampMixin):
    __tablename__ = "service_tickets"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    vendor_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("vendors.id"), nullable=False
    )
    pipefy_card_id: Mapped[str] = mapped_column(
        String(100), unique=True, nullable=False, index=True
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    technical_log: Mapped[str] = mapped_column(Text, nullable=False)
    created_at_ticket: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False
    )
    finished_at_ticket: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )

    vendor: Mapped[Vendor] = relationship(back_populates="tickets")
    sla_metric: Mapped[SLAMetric | None] = relationship(
        back_populates="ticket", uselist=False
    )
    financial_classification: Mapped[FinancialClassification | None] = relationship(
        back_populates="ticket", uselist=False
    )
