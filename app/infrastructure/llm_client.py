from __future__ import annotations

import google.generativeai as genai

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
        genai.configure(api_key=settings.llm_api_key)  # type: ignore[attr-defined]
        self._model = genai.GenerativeModel(  # type: ignore[attr-defined]
            settings.llm_model,
            generation_config={
                "response_mime_type": "application/json",
                "temperature": 0.1,
            },
        )

    async def parse_technical_log(self, raw_text: str) -> TechnicalLogParsed:
        response = await self._model.generate_content_async(
            _PROMPT.format(technical_log=raw_text)
        )
        return TechnicalLogParsed.model_validate_json(response.text)
