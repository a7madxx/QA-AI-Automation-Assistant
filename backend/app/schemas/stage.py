from __future__ import annotations

from enum import Enum
from typing import Any

from pydantic import BaseModel, ConfigDict, Field


class StageStatus(str, Enum):
    not_started = "not_started"
    blocked = "blocked"
    ready = "ready"
    running = "running"
    needs_review = "needs_review"
    failed = "failed"
    completed = "completed"
    skipped = "skipped"


class StageAction(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    id: str
    label: str
    dangerous: bool = False


class StageDefinition(BaseModel):
    model_config = ConfigDict(use_enum_values=True)

    id: str
    name: str
    description: str
    category: str
    enabled: bool = True
    status: StageStatus = StageStatus.not_started
    dependsOn: list[str] = Field(default_factory=list)
    inputs: list[str] = Field(default_factory=list)
    outputs: list[str] = Field(default_factory=list)
    actions: list[StageAction] = Field(default_factory=list)
    latestRunId: str | None = None


class StageListResponse(BaseModel):
    stages: list[StageDefinition]


class StageDetailResponse(BaseModel):
    stage: StageDefinition
    metadata: dict[str, Any] = Field(default_factory=dict)

