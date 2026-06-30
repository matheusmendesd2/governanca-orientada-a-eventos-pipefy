from __future__ import annotations

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse

from app.api.v1.dashboard import router as dashboard_router
from app.api.v1.webhooks import router as webhook_router
from app.core.exceptions import GovernanceError
from app.core.logging_ import configure_logging

configure_logging()

app = FastAPI(
    title="Governança Orientada a Eventos + Pipefy",
    description="Motor de governança automatizado para COE — SLA, classificação OPEX/CAPEX e IA",
    version="0.1.0",
)


@app.exception_handler(GovernanceError)
async def governance_error_handler(
    _request: Request, exc: GovernanceError
) -> JSONResponse:
    return JSONResponse(
        status_code=400 if exc.code == "VALIDATION_ERROR" else 404,
        content={"error": exc.code, "message": exc.message},
    )


@app.exception_handler(Exception)
async def unhandled_error_handler(
    _request: Request, exc: Exception
) -> JSONResponse:
    return JSONResponse(
        status_code=500,
        content={"error": "INTERNAL_ERROR", "message": "Erro interno do servidor"},
    )


app.include_router(webhook_router, prefix="/api/v1")
app.include_router(dashboard_router, prefix="/api/v1")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}
