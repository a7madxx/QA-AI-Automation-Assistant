from __future__ import annotations

from typing import Any

from pydantic import BaseModel, Field

from app.schemas.stage import StageStatus


class StageRunRequest(BaseModel):
    projectId: str = "default"
    options: dict[str, Any] = Field(default_factory=dict)


class WorkerResult(BaseModel):
    status: StageStatus
    artifacts: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)


class StageRunResponse(BaseModel):
    runId: str
    stageId: str
    status: StageStatus
    artifacts: list[str] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    errors: list[str] = Field(default_factory=list)
    runDir: str


class StageRunStatus(BaseModel):
    stageId: str
    status: StageStatus
    startedAt: str | None = None
    completedAt: str | None = None
    error: str | None = None


class RunSummary(BaseModel):
    runId: str
    status: StageStatus
    entryStage: str
    startedAt: str
    completedAt: str | None = None
    runDir: str


class RunListResponse(BaseModel):
    runs: list[RunSummary]


class RunDetailResponse(BaseModel):
    run: dict[str, Any]
    artifacts: list[dict[str, Any]] = Field(default_factory=list)


class RunLogsResponse(BaseModel):
    runId: str
    events: list[dict[str, Any]] = Field(default_factory=list)

