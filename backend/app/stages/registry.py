from __future__ import annotations

from copy import deepcopy

from app.schemas.stage import StageDefinition, StageStatus
from app.stages.definitions import STAGE_DEFINITIONS


class StageRegistry:
    def __init__(self, stages: list[StageDefinition] | None = None) -> None:
        self._stages = {stage.id: stage for stage in stages or STAGE_DEFINITIONS}

    def list(self) -> list[StageDefinition]:
        return [deepcopy(stage) for stage in self._stages.values()]

    def get(self, stage_id: str) -> StageDefinition:
        if stage_id not in self._stages:
            raise KeyError(stage_id)
        return deepcopy(self._stages[stage_id])

    def with_latest_statuses(
        self,
        latest_statuses: dict[str, tuple[StageStatus, str]],
    ) -> list[StageDefinition]:
        stages = self.list()
        completed = {
            stage_id
            for stage_id, (status, _run_id) in latest_statuses.items()
            if status == StageStatus.completed
        }

        for stage in stages:
            if stage.id in latest_statuses:
                status, run_id = latest_statuses[stage.id]
                stage.status = status
                stage.latestRunId = run_id
                continue

            if stage.dependsOn and not all(dep in completed for dep in stage.dependsOn):
                stage.status = StageStatus.blocked
            elif stage.enabled:
                stage.status = StageStatus.ready
            else:
                stage.status = StageStatus.skipped

        return stages

