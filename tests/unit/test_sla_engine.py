from __future__ import annotations

from datetime import UTC, datetime, timedelta, timezone
from decimal import Decimal

from app.domain.sla_engine import calculate_sla


def test_sla_within_limit() -> None:
    created = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)
    finished = datetime(2025, 6, 1, 10, 0, tzinfo=UTC)

    result = calculate_sla(created, finished, sla_limit_hours=4, service_rate=Decimal("1000.00"))

    assert result.exceeded is False
    assert result.elapsed_hours == 2.0
    assert result.penalty_amount is None


def test_sla_exceeded() -> None:
    created = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)
    finished = datetime(2025, 6, 3, 8, 0, tzinfo=UTC)

    result = calculate_sla(created, finished, sla_limit_hours=24, service_rate=Decimal("1000.00"))

    assert result.exceeded is True
    assert result.elapsed_hours == 48.0
    assert result.penalty_amount == Decimal("20.00")


def test_sla_exceeded_penalty_rate() -> None:
    created = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)
    finished = datetime(2025, 6, 2, 8, 0, tzinfo=UTC)

    result = calculate_sla(created, finished, sla_limit_hours=12, service_rate=Decimal("5000.00"))

    assert result.exceeded is True
    assert result.penalty_amount == Decimal("100.00")


def test_sla_exact_boundary() -> None:
    created = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)
    finished = datetime(2025, 6, 1, 12, 0, tzinfo=UTC)

    result = calculate_sla(created, finished, sla_limit_hours=4, service_rate=Decimal("100.00"))

    assert result.exceeded is False
    assert result.penalty_amount is None


def test_sla_not_finished() -> None:
    created = datetime(2025, 6, 1, 8, 0, tzinfo=UTC)

    result = calculate_sla(
        created, finished_at=None, sla_limit_hours=4, service_rate=Decimal("500.00")
    )

    assert result.exceeded is False
    assert result.elapsed_hours == 0.0
    assert result.penalty_amount is None


def test_sla_different_timezone() -> None:
    tz_brt = timezone(timedelta(hours=-3))
    created = datetime(2025, 6, 1, 8, 0, tzinfo=tz_brt)
    finished = datetime(2025, 6, 1, 15, 0, tzinfo=UTC)

    result = calculate_sla(created, finished, sla_limit_hours=6, service_rate=Decimal("1000.00"))

    assert result.elapsed_hours == 4.0
    assert result.exceeded is False
    assert result.penalty_amount is None


def test_sla_weekend_crossing() -> None:
    friday = datetime(2025, 6, 6, 8, 0, tzinfo=UTC)
    monday = datetime(2025, 6, 9, 8, 0, tzinfo=UTC)

    result = calculate_sla(friday, monday, sla_limit_hours=48, service_rate=Decimal("2000.00"))

    assert result.exceeded is True
    assert result.elapsed_hours == 72.0
    assert result.penalty_amount == Decimal("40.00")
