from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.discovery import DiscoveryProgress
from app.services.platform import services

router = APIRouter(tags=["discovery"])


@router.get("/runs/{run_id}/progress", response_model=DiscoveryProgress)
async def get_discovery_progress(run_id: str) -> DiscoveryProgress:
    try:
        payload = services.get_artifact(
            run_id,
            "artifacts/discovery/discovery.progress.json",
        )
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Discovery progress not found") from exc
    return DiscoveryProgress.model_validate(payload)
