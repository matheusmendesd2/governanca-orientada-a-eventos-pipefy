from __future__ import annotations

import uuid
from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field


class WebhookInput(BaseModel):
    pipefy_card_id: str = Field(..., max_length=100, description="ID do card no Pipefy")
    vendor_document: str = Field(
        ..., max_length=20, description="CNPJ do fornecedor"
    )
    vendor_name: str = Field(..., max_length=255, description="Nome do fornecedor")
    category: str = Field(..., max_length=100, description="Categoria do serviço")
    service_rate: Decimal = Field(
        ..., max_digits=12, decimal_places=2, description="Valor do serviço"
    )
    sla_limit_hours: int = Field(
        ..., gt=0, description="Limite de SLA em horas"
    )
    technical_log: str = Field(..., description="Log técnico preenchido pelo técnico")
    created_at_ticket: datetime = Field(
        ..., description="Data/hora de criação do ticket"
    )
    finished_at_ticket: datetime | None = Field(
        None, description="Data/hora de conclusão do ticket"
    )


class WebhookOutput(BaseModel):
    status: str = Field(..., description="Status do processamento")
    ticket_id: uuid.UUID | None = None
    sla_exceeded: bool | None = None
    penalty_amount: Decimal | None = None
    classification: str | None = None
    message: str = Field(..., description="Mensagem de retorno")
