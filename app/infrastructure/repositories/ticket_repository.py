from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.repositories.base import BaseRepository
from app.models.service_ticket import ServiceTicket


class ServiceTicketRepository(BaseRepository[ServiceTicket]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, ServiceTicket)

    async def find_by_pipefy_card_id(self, pipefy_card_id: str) -> ServiceTicket | None:
        result = await self._session.execute(
            select(ServiceTicket).where(
                ServiceTicket.pipefy_card_id == pipefy_card_id
            )
        )
        return result.scalar_one_or_none()
