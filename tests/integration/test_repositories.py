from __future__ import annotations

import uuid
from decimal import Decimal

import pytest

from app.domain.financial_classifier import ClassificationType, ClassifiedByType, classify
from app.domain.sla_engine import calculate_sla
from app.infrastructure.repositories.vendor_repository import VendorRepository
from app.models.vendor import Vendor


@pytest.mark.asyncio
async def test_vendor_repository_add_and_find(session) -> None:
    repo = VendorRepository(session)
    vendor = Vendor(
        id=uuid.uuid4(),
        name="Teste Ltda",
        document="99888777000100",
        sla_limit_hours=24,
        service_rate=Decimal("5000.00"),
    )
    await repo.add(vendor)
    await session.commit()

    found = await repo.find_by_document("99888777000100")
    assert found is not None
    assert found.name == "Teste Ltda"
    assert found.sla_limit_hours == 24


@pytest.mark.asyncio
async def test_vendor_repository_not_found(session) -> None:
    repo = VendorRepository(session)
    found = await repo.find_by_document("00000000000000")
    assert found is None


@pytest.mark.asyncio
async def test_full_flow_sla_and_classification(
    session, vendor, sample_created_at, sample_finished_at
) -> None:
    repo = VendorRepository(session)
    found = await repo.find_by_document(vendor.document)
    assert found is not None

    sla = calculate_sla(
        created_at=sample_created_at,
        finished_at=sample_finished_at,
        sla_limit_hours=found.sla_limit_hours,
        service_rate=found.service_rate,
    )
    assert sla.exceeded is False
    assert sla.penalty_amount is None

    classification = classify("Manutenção/Suporte")
    assert classification.classification == ClassificationType.OPEX
    assert classification.classified_by == ClassifiedByType.RULE
