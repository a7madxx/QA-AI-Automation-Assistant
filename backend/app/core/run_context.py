from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from app.core.artifact_store import ArtifactStore
from app.core.logging import RunLogger


@dataclass
class RunContext:
    run_id: str
    stage_id: str
    project_root: Path
    run_dir: Path
    artifact_dir: Path
    log_dir: Path
    options: dict[str, Any] = field(default_factory=dict)
    artifact_store: ArtifactStore | None = None
    logger: RunLogger | None = None

    @property
    def store(self) -> ArtifactStore:
        if self.artifact_store is None:
            raise RuntimeError("RunContext artifact_store has not been initialized")
        return self.artifact_store

    @property
    def log(self) -> RunLogger:
        if self.logger is None:
            raise RuntimeError("RunContext logger has not been initialized")
        return self.logger

