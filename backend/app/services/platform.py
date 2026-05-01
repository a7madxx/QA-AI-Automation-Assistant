from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from app.core.artifact_store import ArtifactStore
from app.core.config_files import read_model
from app.core.config import AppSettings, load_settings
from app.schemas.model import ModelConfig, ModelProfile
from app.schemas.run import RunSummary
from app.schemas.stage import StageStatus
from app.schemas.system import (
    ActiveSystemResponse,
    RoleStatus,
    SecretStatus,
    SystemsConfig,
    SystemsResponse,
    TargetSystem,
    TargetSystemView,
)
from app.stages.executor import StageExecutor, read_run_status
from app.stages.registry import StageRegistry


class PlatformServices:
    def __init__(self) -> None:
        self.settings: AppSettings = load_settings()
        self.registry = StageRegistry()
        self.executor = StageExecutor(self.settings, self.registry)
        self.systems_config = self._load_systems_config()
        self.model_config = self._load_model_config()

    def _load_model_config(self) -> ModelConfig:
        fallback = {
            "schemaVersion": "1.0.0",
            "activeProfiles": {
                "discovery_reasoning": {
                    "provider": "fake",
                    "model": "fake-discovery-reasoning",
                    "supportsJson": True,
                    "supportsTools": False,
                }
            },
        }
        return read_model(self.settings.model_profiles_config_path, ModelConfig, fallback)

    def _load_systems_config(self) -> SystemsConfig:
        fallback = {
            "schemaVersion": "1.0.0",
            "activeSystemId": "default-local",
            "systems": [
                {
                    "id": "default-local",
                    "name": "Default Local App",
                    "environment": "local",
                    "baseUrl": "http://localhost:3000",
                    "generatedTestsPath": "generated-tests/default-local",
                    "runsPath": "runs/default-local",
                    "roles": [],
                    "discoveryPolicy": {
                        "schemaVersion": "1.0.0",
                        "safeMode": True,
                        "seedPaths": ["/"],
                        "blockedTextPatterns": ["delete", "remove", "logout"],
                    },
                }
            ],
        }
        return read_model(self.settings.systems_config_path, SystemsConfig, fallback)

    def systems_response(self) -> SystemsResponse:
        return SystemsResponse(
            activeSystemId=self.systems_config.activeSystemId,
            systems=[self._system_view(system) for system in self.systems_config.systems],
        )

    def active_system_response(self) -> ActiveSystemResponse:
        return ActiveSystemResponse(system=self._system_view(self.active_system()))

    def active_system(self) -> TargetSystem:
        for system in self.systems_config.systems:
            if system.id == self.systems_config.activeSystemId:
                return system
        raise ValueError(f"Active system not found: {self.systems_config.activeSystemId}")

    def stage_run_options(self, options: dict[str, Any] | None = None) -> dict[str, Any]:
        merged = dict(options or {})
        merged.setdefault("targetSystem", self.active_system().model_dump())
        merged.setdefault("modelConfig", self.model_config.model_dump())
        return merged

    def _system_view(self, system: TargetSystem) -> TargetSystemView:
        return TargetSystemView(
            id=system.id,
            name=system.name,
            environment=system.environment,
            baseUrl=system.baseUrl,
            generatedTestsPath=system.generatedTestsPath,
            runsPath=system.runsPath,
            roles=[
                RoleStatus(
                    roleId=role.roleId,
                    displayName=role.displayName,
                    homePath=role.homePath,
                    enabled=role.enabled,
                    username=self._secret_status(role.usernameEnv),
                    password=self._secret_status(role.passwordEnv),
                    storageStatePath=role.storageStatePath,
                )
                for role in system.roles
            ],
            discoveryPolicy=system.discoveryPolicy,
        )

    def _secret_status(self, env_name: str | None) -> SecretStatus | None:
        if not env_name:
            return None
        return SecretStatus(env=env_name, configured=bool(os.getenv(env_name)))

    def latest_stage_statuses(self) -> dict[str, tuple[StageStatus, str]]:
        latest: dict[str, tuple[StageStatus, str, str]] = {}
        for run_status in self._iter_run_statuses():
            stages = run_status.get("stages", [])
            run_id = run_status.get("runId")
            if not run_id:
                continue
            for stage in stages:
                stage_id = stage.get("stageId")
                status = stage.get("status")
                completed_at = stage.get("completedAt") or stage.get("startedAt") or ""
                if not stage_id or not status:
                    continue
                current = latest.get(stage_id)
                if current is None or completed_at >= current[2]:
                    latest[stage_id] = (StageStatus(status), run_id, completed_at)
        return {stage_id: (status, run_id) for stage_id, (status, run_id, _) in latest.items()}

    def list_runs(self) -> list[RunSummary]:
        runs: list[RunSummary] = []
        for status in self._iter_run_statuses():
            run_id = status["runId"]
            stages = status.get("stages", [{}])
            entry_stage = stages[0].get("stageId", status.get("entryStage", "unknown"))
            run_dir = Path(status["_runDir"])
            runs.append(
                RunSummary(
                    runId=run_id,
                    status=StageStatus(status["status"]),
                    entryStage=entry_stage,
                    startedAt=status.get("startedAt") or "",
                    completedAt=status.get("completedAt"),
                    runDir=str(run_dir),
                )
            )
        runs.sort(key=lambda run: run.startedAt, reverse=True)
        return runs

    def get_run_detail(self, run_id: str) -> tuple[dict[str, Any], list[dict[str, Any]]]:
        run_dir = self._resolve_run_dir(run_id)
        status = read_run_status(run_dir)
        if status is None:
            raise FileNotFoundError(run_id)
        artifacts = ArtifactStore(run_dir).list_files()
        return status, artifacts

    def get_run_logs(self, run_id: str) -> list[dict[str, Any]]:
        run_dir = self._resolve_run_dir(run_id)
        logs_path = run_dir / "logs" / "run.events.jsonl"
        if not logs_path.exists():
            return []
        events: list[dict[str, Any]] = []
        with logs_path.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    events.append(json.loads(line))
        return events

    def get_artifact(self, run_id: str, artifact_path: str) -> Any:
        run_dir = self._resolve_run_dir(run_id)
        store = ArtifactStore(run_dir)
        resolved = (run_dir / artifact_path).resolve()
        if resolved != run_dir and run_dir not in resolved.parents:
            raise ValueError("Artifact path escapes run directory")
        if resolved.suffix == ".json":
            return store.read_json(artifact_path)
        return resolved.read_text(encoding="utf-8")

    def _iter_run_statuses(self) -> list[dict[str, Any]]:
        statuses: list[dict[str, Any]] = []
        for status_file in sorted(self.settings.runs_dir.rglob("run.status.json")):
            run_dir = status_file.parent
            status = read_run_status(run_dir)
            if status is None:
                continue
            status["_runDir"] = str(run_dir)
            statuses.append(status)
        return statuses

    def _resolve_run_dir(self, run_id: str) -> Path:
        runs_root = self.settings.runs_dir.resolve()
        matches = sorted(runs_root.rglob(f"{run_id}/run.status.json"))
        if not matches:
            raise FileNotFoundError(run_id)

        run_dir = matches[0].parent.resolve()
        if run_dir != runs_root and runs_root not in run_dir.parents:
            raise ValueError("Run path escapes runs directory")
        return run_dir

_services: PlatformServices | None = None


def get_services() -> PlatformServices:
    """Lazy accessor for the platform services singleton.

    Defers initialization until first access so that a malformed config
    file or unavailable filesystem does not crash the entire import chain.
    """
    global _services
    if _services is None:
        _services = PlatformServices()
    return _services


# Backward-compatible alias used by route modules.
# Property-style access is not possible at module level, so we use a
# lightweight proxy whose attribute accesses delegate to get_services().
class _ServicesProxy:
    """Transparent proxy that lazily initializes PlatformServices."""

    def __getattr__(self, name: str) -> Any:
        return getattr(get_services(), name)


services: Any = _ServicesProxy()
