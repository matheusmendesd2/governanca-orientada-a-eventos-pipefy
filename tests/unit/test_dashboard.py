from __future__ import annotations

import uuid
from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.base import Base
from app.main import app
from app.models.financial_classification import (
    FinancialClassification,
)
from app.models.service_ticket import ServiceTicket
from app.models.sla_metric import SLAMetric
from app.models.vendor import Vendor

API_KEY = "test-key-123"


@pytest.fixture
def override_settings():
    from app.core.config import settings as _s
    original = _s.api_key
    _s.api_key = API_KEY
    yield
    _s.api_key = original


async def seed_data(session: AsyncSession) -> None:
    vendor = Vendor(
        id=uuid.uuid4(),
        name="Tech Ltda",
        document="11111111000100",
        sla_limit_hours=24,
        service_rate=Decimal("5000.00"),
    )
    session.add(vendor)

    base = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)
    tickets_data = [
        (base, base + timedelta(hours=20), "Manutenção/Suporte", False),
        (base, base + timedelta(hours=30), "Instalação de Ativo/Nova Rede", True),
        (base, None, "Suporte Técnico", False),
    ]

    for i, (created, finished, category, exceeded) in enumerate(tickets_data):
        ticket = ServiceTicket(
            id=uuid.uuid4(),
            vendor_id=vendor.id,
            pipefy_card_id=f"card_{i}",
            category=category,
            technical_log=f"Log {i}",
            created_at_ticket=created,
            finished_at_ticket=finished,
        )
        session.add(ticket)
        await session.flush()

        sla_breach = SLAMetric(
            id=uuid.uuid4(),
            ticket_id=ticket.id,
            sla_limit_hours=24,
            started_at=created,
            finished_at=finished or created,
            exceeded=exceeded,
            penalty_amount=Decimal("100.00") if exceeded else None,
        )
        session.add(sla_breach)

        from app.domain.financial_classifier import classify as _classify
        cls_result = _classify(category)
        classification = FinancialClassification(
            id=uuid.uuid4(),
            ticket_id=ticket.id,
            category=category,
            classification=cls_result.classification,
            classified_by=cls_result.classified_by,
        )
        session.add(classification)

    await session.commit()


@pytest.mark.asyncio
async def test_summary(
    override_settings, override_session_dep, engine, session
) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await seed_data(session)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/api/v1/dashboard/summary",
            headers={"X-API-Key": API_KEY},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert data["total_tickets"] == 3
    assert data["sla_compliance_rate"] == pytest.approx(66.67, rel=0.1)
    assert data["total_penalties"] == "100.00"
    assert data["opex_count"] == 2
    assert data["capex_count"] == 1


@pytest.mark.asyncio
async def test_vendor_performance(
    override_settings, override_session_dep, engine, session
) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    await seed_data(session)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/api/v1/dashboard/vendor-performance",
            headers={"X-API-Key": API_KEY},
        )
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 1
    assert data[0]["vendor_name"] == "Tech Ltda"
    assert data[0]["total_tickets"] == 3
    assert data[0]["sla_breaches"] == 1
    assert data[0]["compliance_rate"] == pytest.approx(66.67, rel=0.1)


@pytest.mark.asyncio
async def test_dashboard_requires_auth(
    override_settings, override_session_dep, engine, session
) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/dashboard/summary")
    assert resp.status_code == 401


@pytest.mark.asyncio
async def test_dashboard_wrong_key(
    override_settings, override_session_dep, engine, session
) -> None:
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get(
            "/api/v1/dashboard/summary",
            headers={"X-API-Key": "wrong-key"},
        )
    assert resp.status_code == 401
