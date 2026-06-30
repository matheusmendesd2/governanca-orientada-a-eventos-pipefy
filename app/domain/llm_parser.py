from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel


class TechnicalLogParsed(BaseModel):
    causa_raiz: str
    componente_afetado: str
    houve_negligencia_tecnica: bool


class LLMParser(ABC):
    @abstractmethod
    async def parse_technical_log(self, raw_text: str) -> TechnicalLogParsed:
        ...
