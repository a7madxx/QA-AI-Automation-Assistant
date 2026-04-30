from __future__ import annotations

from pathlib import Path
from typing import Any

from app.core.artifact_store import ArtifactStore
from app.core.ids import utc_timestamp


class RunLogger:
    def __init__(self, store: ArtifactStore, run_id: str, stage_id: str) -> None:
        self.store = store
        self.run_id = run_id
        self.stage_id = stage_id

    def event(
        self,
        level: str,
        message: str,
        metadata: dict[str, Any] | None = None,
    ) -> Path:
        return self.store.append_jsonl(
            "logs/run.events.jsonl",
            {
                "timestamp": utc_timestamp(),
                "runId": self.run_id,
                "stageId": self.stage_id,
                "level": level,
                "message": message,
                "metadata": metadata or {},
            },
        )

