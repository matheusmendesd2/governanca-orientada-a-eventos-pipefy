from __future__ import annotations

from collections.abc import AsyncGenerator

from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.database.session import async_session_factory
from app.infrastructure.graphql_client import PipefyGraphQLClient
from app.infrastructure.repositories.ticket_repository import ServiceTicketRepository
from app.infrastructure.repositories.vendor_repository import VendorRepository


async def get_session() -> AsyncGenerator[AsyncSession]:
    async with async_session_factory() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_vendor_repository(
    session: AsyncSession = Depends(get_session),
) -> VendorRepository:
    return VendorRepository(session)


async def get_ticket_repository(
    session: AsyncSession = Depends(get_session),
) -> ServiceTicketRepository:
    return ServiceTicketRepository(session)


async def get_pipefy_client() -> PipefyGraphQLClient:
    return PipefyGraphQLClient()
