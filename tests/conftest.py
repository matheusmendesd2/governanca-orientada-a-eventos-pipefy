from __future__ import annotations

import uuid
from collections.abc import AsyncGenerator
from datetime import UTC, datetime
from decimal import Decimal

import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.deps import get_session
from app.infrastructure.database.base import Base
from app.models import financial_classification as _fc  # noqa: F401
from app.models import service_ticket as _st  # noqa: F401
from app.models import sla_metric as _sm  # noqa: F401
from app.models import vendor as _vd  # noqa: F401
from app.models.vendor import Vendor

TEST_DATABASE_URL = "sqlite+aiosqlite://"


@pytest_asyncio.fixture(loop_scope="function")
async def engine():
    engine = create_async_engine(TEST_DATABASE_URL, echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield engine
    await engine.dispose()


@pytest_asyncio.fixture(loop_scope="function")
async def session(engine) -> AsyncGenerator[AsyncSession]:
    factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with factory() as s:
        yield s


@pytest.fixture
def override_session_dep(engine):
    from app.main import app as _app

    factory = async_sessionmaker(
        engine, class_=AsyncSession, expire_on_commit=False
    )

    async def test_get_session() -> AsyncGenerator[AsyncSession]:
        async with factory() as s:
            try:
                yield s
                await s.commit()
            except Exception:
                await s.rollback()
                raise

    _app.dependency_overrides[get_session] = test_get_session
    yield
    _app.dependency_overrides.clear()


@pytest_asyncio.fixture(loop_scope="function")
async def vendor(session: AsyncSession) -> Vendor:
    v = Vendor(
        id=uuid.uuid4(),
        name="Tech Solutions Ltda",
        document="11222333000181",
        sla_limit_hours=48,
        service_rate=Decimal("15000.00"),
    )
    session.add(v)
    await session.commit()
    return v


@pytest.fixture
def sample_pipefy_card_id() -> str:
    return "card_12345"


@pytest.fixture
def sample_created_at() -> datetime:
    return datetime(2025, 6, 1, 8, 0, tzinfo=UTC)


@pytest.fixture
def sample_finished_at() -> datetime:
    return datetime(2025, 6, 2, 8, 0, tzinfo=UTC)
