from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal

PENALTY_RATE = Decimal("0.02")


@dataclass(frozen=True)
class SLAResult:
    exceeded: bool
    elapsed_hours: float
    sla_limit_hours: int
    penalty_amount: Decimal | None


def calculate_sla(
    created_at: datetime,
    finished_at: datetime | None,
    sla_limit_hours: int,
    service_rate: Decimal,
) -> SLAResult:
    if finished_at is None:
        return SLAResult(
            exceeded=False,
            elapsed_hours=0.0,
            sla_limit_hours=sla_limit_hours,
            penalty_amount=None,
        )

    elapsed = (finished_at - created_at).total_seconds() / 3600.0
    exceeded = elapsed > sla_limit_hours

    penalty: Decimal | None = None
    if exceeded:
        penalty = (service_rate * PENALTY_RATE).quantize(Decimal("0.01"))

    return SLAResult(
        exceeded=exceeded,
        elapsed_hours=round(elapsed, 2),
        sla_limit_hours=sla_limit_hours,
        penalty_amount=penalty,
    )
