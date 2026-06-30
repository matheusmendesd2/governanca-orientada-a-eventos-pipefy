from __future__ import annotations

from typing import Any, cast

from httpx import AsyncClient

from app.core.config import settings

_UPDATE_CARD_MUTATION = """
mutation UpdateCard($id: String!, $fields: [FieldInput!]!) {
  updateCard(input: { card_id: $id, fields: $fields }) {
    card { id }
  }
}
"""


class PipefyGraphQLClient:
    def __init__(self) -> None:
        self._headers = {
            "Authorization": f"Bearer {settings.pipefy_token}",
            "Content-Type": "application/json",
        }

    async def update_card_fields(
        self, card_id: str, fields: list[dict[str, str]]
    ) -> dict[str, Any]:
        async with AsyncClient(
            base_url=settings.pipefy_api_url, headers=self._headers
        ) as client:
            response = await client.post(
                "",
                json={
                    "query": _UPDATE_CARD_MUTATION,
                    "variables": {"id": card_id, "fields": fields},
                },
            )
            response.raise_for_status()
            data: dict[str, Any] = response.json()
            if "errors" in data:
                raise RuntimeError(f"Pipefy GraphQL error: {data['errors']}")
            return cast(dict[str, Any], data["data"])
