from __future__ import annotations

from fastapi import APIRouter

from app.schemas.system import ActiveSystemResponse, SystemsResponse
from app.services.platform import services

router = APIRouter(tags=["systems"])


@router.get("", response_model=SystemsResponse)
@router.get("/", response_model=SystemsResponse, include_in_schema=False)
async def list_systems() -> SystemsResponse:
    return services.systems_response()


@router.get("/active", response_model=ActiveSystemResponse)
async def get_active_system() -> ActiveSystemResponse:
    return services.active_system_response()
