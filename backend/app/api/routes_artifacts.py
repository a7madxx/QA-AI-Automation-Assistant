from __future__ import annotations

from fastapi import APIRouter, HTTPException
from fastapi.responses import JSONResponse, PlainTextResponse

from app.services.platform import services

router = APIRouter(tags=["artifacts"])


@router.get("")
@router.get("/", include_in_schema=False)
async def list_artifacts(runId: str) -> dict[str, object]:
    try:
        _run, artifacts = services.get_run_detail(runId)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Unknown run") from exc
    return {"runId": runId, "artifacts": artifacts}


@router.get("/{run_id}/{artifact_path:path}")
async def get_artifact(run_id: str, artifact_path: str):
    try:
        artifact = services.get_artifact(run_id, artifact_path)
    except FileNotFoundError as exc:
        raise HTTPException(status_code=404, detail="Unknown artifact") from exc
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    if isinstance(artifact, dict) or isinstance(artifact, list):
        return JSONResponse(artifact)
    return PlainTextResponse(str(artifact))
