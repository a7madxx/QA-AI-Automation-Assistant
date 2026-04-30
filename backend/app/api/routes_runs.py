from __future__ import annotations

from fastapi import APIRouter, HTTPException

from app.schemas.run import RunDetailResponse, RunListResponse, RunLogsResponse
from app.services.platform import services

router = APIRouter(tags=["runs"])


@router.get("", response_model=RunListResponse)
@router.get("/", response_model=RunListResponse, include_in_schema=False)
async def list_runs() -> RunListResponse:
    return RunListResponse(runs=services.list_runs())


@router.get("/{run_id}", response_model=RunDetailResponse)
async def get_run(run_id: str) -> RunDetailResponse:
    try:
        run, artifacts = services.get_run_detail(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Unknown run") from exc
    return RunDetailResponse(run=run, artifacts=artifacts)


@router.get("/{run_id}/logs", response_model=RunLogsResponse)
async def get_run_logs(run_id: str) -> RunLogsResponse:
    try:
        events = services.get_run_logs(run_id)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Unknown run") from exc
    return RunLogsResponse(runId=run_id, events=events)


@router.post("/{run_id}/cancel")
async def cancel_run(run_id: str) -> dict[str, str]:
    return {
        "runId": run_id,
        "status": "not_supported",
        "message": "Cancellation will be implemented when long-running workers exist.",
    }

