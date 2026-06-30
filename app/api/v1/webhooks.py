from __future__ import annotations

import uuid

from fastapi import APIRouter, Depends

from app.api.deps import get_ticket_repository, get_vendor_repository
from app.api.v1.schemas import WebhookInput, WebhookOutput
from app.core.exceptions import VendorNotFoundError
from app.domain.financial_classifier import classify
from app.domain.sla_engine import calculate_sla
from app.infrastructure.repositories.ticket_repository import ServiceTicketRepository
from app.infrastructure.repositories.vendor_repository import VendorRepository
from app.models.service_ticket import ServiceTicket

router = APIRouter(prefix="/webhook", tags=["webhook"])


@router.post("/pipefy", response_model=WebhookOutput, status_code=201)
async def receive_pipefy_webhook(
    payload: WebhookInput,
    vendor_repo: VendorRepository = Depends(get_vendor_repository),
    ticket_repo: ServiceTicketRepository = Depends(get_ticket_repository),
) -> WebhookOutput:
    vendor = await vendor_repo.find_by_document(payload.vendor_document)
    if vendor is None:
        raise VendorNotFoundError(payload.vendor_document)

    sla_result = calculate_sla(
        created_at=payload.created_at_ticket,
        finished_at=payload.finished_at_ticket,
        sla_limit_hours=vendor.sla_limit_hours,
        service_rate=payload.service_rate,
    )

    classification = classify(payload.category)

    ticket = ServiceTicket(
        id=uuid.uuid4(),
        vendor_id=vendor.id,
        pipefy_card_id=payload.pipefy_card_id,
        category=payload.category,
        technical_log=payload.technical_log,
        created_at_ticket=payload.created_at_ticket,
        finished_at_ticket=payload.finished_at_ticket,
    )
    await ticket_repo.add(ticket)

    return WebhookOutput(
        status="accepted",
        ticket_id=ticket.id,
        sla_exceeded=sla_result.exceeded,
        penalty_amount=sla_result.penalty_amount,
        classification=classification.classification.value,
        message="Ticket recebido e processado com sucesso",
    )
