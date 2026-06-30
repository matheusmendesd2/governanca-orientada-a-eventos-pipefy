from __future__ import annotations

from fastapi import Header, HTTPException

from app.core.config import settings


async def verify_api_key(x_api_key: str | None = Header(None)) -> None:
    if not settings.api_key:
        return
    if x_api_key is None:
        raise HTTPException(status_code=401, detail="Missing API Key")
    if x_api_key != settings.api_key:
        raise HTTPException(status_code=401, detail="Invalid API Key")
