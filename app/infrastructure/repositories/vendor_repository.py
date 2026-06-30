from __future__ import annotations

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.infrastructure.repositories.base import BaseRepository
from app.models.vendor import Vendor


class VendorRepository(BaseRepository[Vendor]):
    def __init__(self, session: AsyncSession) -> None:
        super().__init__(session, Vendor)

    async def find_by_document(self, document: str) -> Vendor | None:
        result = await self._session.execute(
            select(Vendor).where(Vendor.document == document)
        )
        return result.scalar_one_or_none()
