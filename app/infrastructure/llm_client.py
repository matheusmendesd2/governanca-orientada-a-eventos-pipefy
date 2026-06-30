from __future__ import annotations

from google import genai
from google.genai import types

from app.core.config import settings
from app.domain.llm_parser import LLMParser, TechnicalLogParsed

_PROMPT = """
Analise o log técnico abaixo e extraia as seguintes informações em formato JSON:
- causa_raiz: a causa raiz do problema identificado
- componente_afetado: qual componente ou equipamento foi afetado
- houve_negligencia_tecnica: true se houve negligência técnica, false caso contrário

Log técnico:
{technical_log}

Responda APENAS com o JSON, sem formatação adicional.
""".strip()


class GeminiLLMParser(LLMParser):
    def __init__(self) -> None:
        self._client = genai.Client(api_key=settings.llm_api_key)

    async def parse_technical_log(self, raw_text: str) -> TechnicalLogParsed:
        response = await self._client.aio.models.generate_content(
            model=settings.llm_model,
            contents=_PROMPT.format(technical_log=raw_text),
            config=types.GenerateContentConfig(
                temperature=0.1,
            ),
        )
        text = response.text or "{}"
        return TechnicalLogParsed.model_validate_json(text)
