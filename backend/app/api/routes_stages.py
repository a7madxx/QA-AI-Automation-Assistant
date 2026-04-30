from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.run import StageRunRequest, StageRunResponse
from app.schemas.stage import StageDetailResponse, StageListResponse
from app.services.platform import services

router = APIRouter(tags=["stages"])


@router.get("", response_model=StageListResponse)
@router.get("/", response_model=StageListResponse, include_in_schema=False)
async def list_stages() -> StageListResponse:
    stages = services.registry.with_latest_statuses(services.latest_stage_statuses())
    return StageListResponse(stages=stages)


@router.get("/{stage_id}", response_model=StageDetailResponse)
async def get_stage(stage_id: str) -> StageDetailResponse:
    try:
        stage = services.registry.get(stage_id)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown stage") from exc

    latest = services.latest_stage_statuses()
    for resolved in services.registry.with_latest_statuses(latest):
        if resolved.id == stage.id:
            stage = resolved
            break

    return StageDetailResponse(
        stage=stage,
        metadata={
            "implementation": "fake-worker",
            "artifactFirst": True,
        },
    )


@router.post("/{stage_id}/run", response_model=StageRunResponse)
async def run_stage(stage_id: str, request: StageRunRequest) -> StageRunResponse:
    try:
        request.options = services.stage_run_options(request.options)
        return await services.executor.run_stage(stage_id, request)
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="Unknown stage") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
