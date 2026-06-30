from __future__ import annotations

import enum
import uuid
from typing import TYPE_CHECKING

from sqlalchemy import Enum, ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.infrastructure.database.base import Base, TimestampMixin

if TYPE_CHECKING:
    from app.models.service_ticket import ServiceTicket


class ClassificationType(enum.StrEnum):
    OPEX = "OPEX"
    CAPEX = "CAPEX"


class ClassifiedByType(enum.StrEnum):
    RULE = "RULE"
    LLM = "LLM"


class FinancialClassification(Base, TimestampMixin):
    __tablename__ = "financial_classifications"

    id: Mapped[uuid.UUID] = mapped_column(primary_key=True, default=uuid.uuid4)
    ticket_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("service_tickets.id"), unique=True, nullable=False
    )
    category: Mapped[str] = mapped_column(String(100), nullable=False)
    classification: Mapped[ClassificationType] = mapped_column(
        Enum(ClassificationType, name="classification_type"), nullable=False
    )
    classified_by: Mapped[ClassifiedByType] = mapped_column(
        Enum(ClassifiedByType, name="classified_by_type"), nullable=False
    )

    ticket: Mapped[ServiceTicket] = relationship(
        back_populates="financial_classification"
    )
