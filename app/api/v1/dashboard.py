from __future__ import annotations

from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_session
from app.core.security import verify_api_key
from app.models.financial_classification import ClassificationType, FinancialClassification
from app.models.service_ticket import ServiceTicket
from app.models.sla_metric import SLAMetric
from app.models.vendor import Vendor

router = APIRouter(
    prefix="/dashboard",
    tags=["dashboard"],
    dependencies=[Depends(verify_api_key)],
)


class SummaryResponse(BaseModel):
    total_tickets: int = 0
    sla_compliance_rate: float = 0.0
    total_penalties: Decimal = Decimal("0.00")
    opex_count: int = 0
    capex_count: int = 0
    avg_resolution_hours: float = 0.0


class VendorPerformanceItem(BaseModel):
    vendor_name: str
    total_tickets: int = 0
    sla_breaches: int = 0
    penalty_total: Decimal = Decimal("0.00")
    compliance_rate: float = 0.0


class MonthlyTrendItem(BaseModel):
    month: str
    tickets_count: int = 0
    sla_breaches: int = 0
    penalties: Decimal = Decimal("0.00")
    opex: int = 0
    capex: int = 0


@router.get("/summary", response_model=SummaryResponse)
async def dashboard_summary(
    session: AsyncSession = Depends(get_session),
) -> SummaryResponse:
    total = await session.scalar(select(func.count(ServiceTicket.id)))
    total_tickets = total or 0

    breaches = await session.scalar(
        select(func.count(SLAMetric.id)).where(SLAMetric.exceeded == True)  # noqa: E712
    )
    sla_breaches = breaches or 0

    sla_compliance_rate = 0.0
    if total_tickets > 0:
        sla_compliance_rate = round(
            ((total_tickets - sla_breaches) / total_tickets) * 100, 2
        )

    penalties = await session.scalar(select(func.coalesce(func.sum(SLAMetric.penalty_amount), 0)))
    total_penalties = Decimal(str(penalties or 0))

    opex = await session.scalar(
        select(func.count(FinancialClassification.id)).where(
            FinancialClassification.classification == ClassificationType.OPEX
        )
    )
    capex = await session.scalar(
        select(func.count(FinancialClassification.id)).where(
            FinancialClassification.classification == ClassificationType.CAPEX
        )
    )

    avg_hours = await session.scalar(
        select(
            func.avg(
                func.julianday(SLAMetric.finished_at)
                - func.julianday(SLAMetric.started_at)
            )
            * 24
        )
    )
    avg_resolution_hours = round(float(avg_hours or 0), 2)

    return SummaryResponse(
        total_tickets=total_tickets,
        sla_compliance_rate=sla_compliance_rate,
        total_penalties=total_penalties,
        opex_count=opex or 0,
        capex_count=capex or 0,
        avg_resolution_hours=avg_resolution_hours,
    )


@router.get("/vendor-performance", response_model=list[VendorPerformanceItem])
async def vendor_performance(
    session: AsyncSession = Depends(get_session),
) -> list[VendorPerformanceItem]:
    stmt = (
        select(
            Vendor.name,
            func.count(ServiceTicket.id).label("total_tickets"),
            func.count(SLAMetric.id).filter(SLAMetric.exceeded == True).label("sla_breaches"),  # noqa: E712
            func.coalesce(func.sum(SLAMetric.penalty_amount), 0).label("penalty_total"),
        )
        .join(Vendor, ServiceTicket.vendor_id == Vendor.id)
        .outerjoin(SLAMetric, ServiceTicket.id == SLAMetric.ticket_id)
        .group_by(Vendor.id, Vendor.name)
    )
    result = await session.execute(stmt)
    rows = result.all()

    items: list[VendorPerformanceItem] = []
    for row in rows:
        total = row.total_tickets or 0
        breaches = row.sla_breaches or 0
        compliance = 0.0
        if total > 0:
            compliance = round(((total - breaches) / total) * 100, 2)
        items.append(
            VendorPerformanceItem(
                vendor_name=row.name,
                total_tickets=total,
                sla_breaches=breaches,
                penalty_total=Decimal(str(row.penalty_total or 0)),
                compliance_rate=compliance,
            )
        )
    return items


@router.get("/monthly-trends", response_model=list[MonthlyTrendItem])
async def monthly_trends(
    months: int = Query(6, ge=1, le=24),
    session: AsyncSession = Depends(get_session),
) -> list[MonthlyTrendItem]:
    cutoff = datetime.now()
    stmt = (
        select(
            func.strftime("%Y-%m", ServiceTicket.created_at_ticket).label("month"),
            func.count(ServiceTicket.id).label("tickets_count"),
            func.count(SLAMetric.id).filter(SLAMetric.exceeded == True).label("sla_breaches"),  # noqa: E712
            func.coalesce(func.sum(SLAMetric.penalty_amount), 0).label("penalties"),
            func.count(FinancialClassification.id)
            .filter(FinancialClassification.classification == ClassificationType.OPEX)
            .label("opex"),
            func.count(FinancialClassification.id)
            .filter(FinancialClassification.classification == ClassificationType.CAPEX)
            .label("capex"),
        )
        .outerjoin(SLAMetric, ServiceTicket.id == SLAMetric.ticket_id)
        .outerjoin(
            FinancialClassification,
            ServiceTicket.id == FinancialClassification.ticket_id,
        )
        .where(ServiceTicket.created_at_ticket >= cutoff)
        .group_by(func.strftime("%Y-%m", ServiceTicket.created_at_ticket))
        .order_by("month")
    )
    result = await session.execute(stmt)
    rows = result.all()

    return [
        MonthlyTrendItem(
            month=row.month or "",
            tickets_count=row.tickets_count or 0,
            sla_breaches=row.sla_breaches or 0,
            penalties=Decimal(str(row.penalties or 0)),
            opex=row.opex or 0,
            capex=row.capex or 0,
        )
        for row in rows
    ]
