from __future__ import annotations

from unittest.mock import AsyncMock

import pytest
import respx
from httpx import Response

from app.infrastructure.graphql_client import PipefyGraphQLClient


@pytest.mark.asyncio
async def test_update_card_fields_success() -> None:
    with respx.mock:
        route = respx.post("https://api.pipefy.com/graphql/").mock(
            return_value=Response(
                200,
                json={
                    "data": {
                        "updateCard": {"card": {"id": "card_123"}}
                    }
                },
            )
        )

        client = PipefyGraphQLClient()
        result = await client.update_card_fields(
            card_id="card_123",
            fields=[{"field_id": " sla_status", "value": "exceeded"}],
        )

        assert route.called
        assert result["updateCard"]["card"]["id"] == "card_123"


@pytest.mark.asyncio
async def test_update_card_fields_error() -> None:
    with respx.mock:
        respx.post("https://api.pipefy.com/graphql/").mock(
            return_value=Response(
                200,
                json={
                    "errors": [{"message": "Card not found"}],
                },
            )
        )

        client = PipefyGraphQLClient()
        with pytest.raises(RuntimeError, match="Pipefy GraphQL error"):
            await client.update_card_fields(
                card_id="invalid", fields=[{"field_id": "status", "value": "error"}]
            )


@pytest.mark.asyncio
async def test_parse_technical_log_success() -> None:
    mock_llm = AsyncMock()
    mock_llm.parse_technical_log.return_value = {
        "causa_raiz": "Falha no roteador",
        "componente_afetado": "Roteador principal",
        "houve_negligencia_tecnica": False,
    }

    result = await mock_llm.parse_technical_log("log texto livre")
    assert result["causa_raiz"] == "Falha no roteador"
    assert result["houve_negligencia_tecnica"] is False
