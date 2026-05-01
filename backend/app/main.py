from __future__ import annotations

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import (
    routes_artifacts,
    routes_discovery,
    routes_mcp,
    routes_models,
    routes_runs,
    routes_stages,
    routes_systems,
)
from app.services.platform import services

app = FastAPI(title=services.settings.app_name)

app.add_middleware(
    CORSMiddleware,
    allow_origins=list(services.settings.cors_origins),
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(routes_stages.router, prefix="/api/stages")
app.include_router(routes_runs.router, prefix="/api/runs")
app.include_router(routes_models.router, prefix="/api/models")
app.include_router(routes_mcp.router, prefix="/api/mcp")
app.include_router(routes_artifacts.router, prefix="/api/artifacts")
app.include_router(routes_systems.router, prefix="/api/systems")
app.include_router(routes_discovery.router, prefix="/api/discovery")


@app.get("/api/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "app": services.settings.app_name}
