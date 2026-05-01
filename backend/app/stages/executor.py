from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.core.artifact_store import ArtifactStore
from app.core.config import AppSettings
from app.core.ids import generate_run_id, utc_timestamp
from app.core.logging import RunLogger
from app.core.run_context import RunContext
from app.schemas.run import StageRunRequest, StageRunResponse
from app.schemas.stage import StageStatus
from app.stages.registry import StageRegistry
from app.workers.base import BaseWorker
from app.workers.configure_models import ConfigureModelsWorker
from app.workers.connect_playwright_mcp import ConnectPlaywrightMCPWorker
from app.workers.fake import FakeStageWorker
from app.workers.runtime_discovery import RuntimeDiscoveryWorker


class StageExecutor:
    def __init__(self, settings: AppSettings, registry: StageRegistry) -> None:
        self.settings = settings
        self.registry = registry

    async def run_stage(
        self,
        stage_id: str,
        request: StageRunRequest,
    ) -> StageRunResponse:
        stage = self.registry.get(stage_id)
        if not stage.enabled:
            raise ValueError(f"Stage is disabled: {stage_id}")

        run_root = self._run_root_for_request(request)
        self._enforce_dependencies(stage_id, stage.dependsOn, run_root)
        run_id = generate_run_id(self.settings.runs_dir)
        run_dir = run_root / run_id
        artifact_dir = run_dir / "artifacts"
        log_dir = run_dir / "logs"
        self._create_run_dirs(run_dir)

        store = ArtifactStore(run_dir)
        logger = RunLogger(store, run_id, stage_id)
        context = RunContext(
            run_id=run_id,
            stage_id=stage_id,
            project_root=self.settings.project_root,
            run_dir=run_dir,
            artifact_dir=artifact_dir,
            log_dir=log_dir,
            options=request.options,
            artifact_store=store,
            logger=logger,
        )

        started_at = utc_timestamp()
        store.write_json(
            "run.request.json",
            {
                "schemaVersion": "1.0.0",
                "artifactType": "run-request",
                "runId": run_id,
                "entryStage": stage_id,
                "environment": request.options.get("environment", "local"),
                "requestedBy": request.projectId,
                "targetSystemId": request.options.get("targetSystem", {}).get("id"),
                "options": request.options,
            },
        )
        self._write_run_status(
            store,
            run_id=run_id,
            stage_id=stage_id,
            status=StageStatus.running,
            started_at=started_at,
            target_system_id=request.options.get("targetSystem", {}).get("id"),
        )

        logger.event("info", "Run created", {"stageId": stage_id})
        worker = self._worker_for(stage.id, stage)

        try:
            result = await worker.run(context)
            completed_at = utc_timestamp()
            self._write_run_status(
                store,
                run_id=run_id,
                stage_id=stage_id,
                status=result.status,
                started_at=started_at,
                completed_at=completed_at,
                target_system_id=request.options.get("targetSystem", {}).get("id"),
            )
            return StageRunResponse(
                runId=run_id,
                stageId=stage_id,
                status=result.status,
                artifacts=result.artifacts,
                warnings=result.warnings,
                errors=result.errors,
                runDir=str(run_dir),
            )
        except Exception as exc:
            completed_at = utc_timestamp()
            logger.event("error", "Stage failed", {"error": str(exc)})
            self._write_run_status(
                store,
                run_id=run_id,
                stage_id=stage_id,
                status=StageStatus.failed,
                started_at=started_at,
                completed_at=completed_at,
                error=str(exc),
                target_system_id=request.options.get("targetSystem", {}).get("id"),
            )
            return StageRunResponse(
                runId=run_id,
                stageId=stage_id,
                status=StageStatus.failed,
                errors=[str(exc)],
                runDir=str(run_dir),
            )

    def _worker_for(self, stage_id: str, stage) -> BaseWorker:
        if stage_id == "configure-models":
            return ConfigureModelsWorker()
        if stage_id == "connect-playwright-mcp":
            return ConnectPlaywrightMCPWorker(self.settings)
        if stage_id == "discover-app":
            return RuntimeDiscoveryWorker(self.settings)
        return FakeStageWorker(stage)

    def _enforce_dependencies(
        self,
        stage_id: str,
        dependencies: list[str],
        run_root: Path,
    ) -> None:
        if not dependencies:
            return

        completed = self._completed_stage_ids(run_root)
        missing = [dependency for dependency in dependencies if dependency not in completed]
        if missing:
            joined = ", ".join(missing)
            raise ValueError(
                f"Stage '{stage_id}' is blocked. Complete required dependencies first: {joined}"
            )

    def _completed_stage_ids(self, run_root: Path) -> set[str]:
        completed: set[str] = set()
        for status_file in sorted(run_root.rglob("run.status.json")):
            status = read_run_status(status_file.parent)
            if status is None:
                continue
            for stage_status in status.get("stages", []):
                if stage_status.get("status") == StageStatus.completed.value:
                    stage_id = stage_status.get("stageId")
                    if stage_id:
                        completed.add(stage_id)
        return completed

    def _run_root_for_request(self, request: StageRunRequest) -> Path:
        runs_path = request.options.get("targetSystem", {}).get("runsPath")
        if runs_path:
            candidate = (self.settings.project_root / runs_path).resolve()
        else:
            candidate = self.settings.runs_dir.resolve()

        project_root = self.settings.project_root.resolve()
        if candidate != project_root and project_root not in candidate.parents:
            raise ValueError(f"Runs path escapes project root: {runs_path}")

        candidate.mkdir(parents=True, exist_ok=True)
        return candidate

    def _create_run_dirs(self, run_dir: Path) -> None:
        folders = [
            run_dir / "logs",
            run_dir / "artifacts" / "config",
            run_dir / "artifacts" / "integration",
            run_dir / "artifacts" / "discovery",
            run_dir / "artifacts" / "app-map",
            run_dir / "artifacts" / "locators",
            run_dir / "artifacts" / "codegen",
            run_dir / "artifacts" / "generation",
            run_dir / "artifacts" / "validation",
            run_dir / "artifacts" / "scenarios",
            run_dir / "artifacts" / "execution",
            run_dir / "artifacts" / "drift",
            run_dir / "artifacts" / "stages",
        ]
        for folder in folders:
            folder.mkdir(parents=True, exist_ok=True)

    def _write_run_status(
        self,
        store: ArtifactStore,
        *,
        run_id: str,
        stage_id: str,
        status: StageStatus,
        started_at: str,
        completed_at: str | None = None,
        error: str | None = None,
        target_system_id: str | None = None,
    ) -> None:
        new_stage_entry = {
            "stageId": stage_id,
            "status": status.value,
            "startedAt": started_at,
            "completedAt": completed_at,
            "error": error,
        }

        # Merge with existing status to preserve prior stage entries
        existing: dict[str, Any] | None = None
        if store.exists("run.status.json"):
            try:
                existing = store.read_json("run.status.json")
            except Exception:
                existing = None

        if existing is not None:
            stages = existing.get("stages", [])
            # Replace existing entry for this stageId, or append
            merged = [s for s in stages if s.get("stageId") != stage_id]
            merged.append(new_stage_entry)
            existing["status"] = status.value
            existing["completedAt"] = completed_at
            existing["stages"] = merged
            store.write_json("run.status.json", existing)
        else:
            store.write_json(
                "run.status.json",
                {
                    "schemaVersion": "1.0.0",
                    "artifactType": "run-status",
                    "runId": run_id,
                    "status": status.value,
                    "targetSystemId": target_system_id,
                    "startedAt": started_at,
                    "completedAt": completed_at,
                    "stages": [new_stage_entry],
                },
            )


def read_run_status(path: Path) -> dict[str, Any] | None:
    status_file = path / "run.status.json"
    if not status_file.exists():
        return None
    with status_file.open("r", encoding="utf-8") as file:
        return json.load(file)
