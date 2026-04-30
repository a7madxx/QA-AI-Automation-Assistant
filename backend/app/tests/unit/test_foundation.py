from __future__ import annotations

from pathlib import Path

import pytest

from app.core.artifact_store import ArtifactStore
from app.core.logging import RunLogger
from app.core.run_context import RunContext
from app.schemas.stage import StageStatus
from app.services.mcp_service import MCPService
from app.services.platform import services
from app.stages.registry import StageRegistry
from app.workers.fake import FakeStageWorker


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def test_stage_registry_lists_initial_stages() -> None:
    stages = StageRegistry().list()

    assert len(stages) >= 10
    assert stages[0].id == "configure-project"
    assert any(stage.id == "discover-app" for stage in stages)


def test_active_system_is_asas_lms() -> None:
    active_system = services.active_system_response().system

    assert active_system.id == "asas-lms-staging"
    assert active_system.name == "ASAS LMS"
    assert active_system.environment == "Staging"
    assert active_system.roles[0].roleId == "admin"
    assert active_system.discoveryPolicy.conditionalRules[0].actionTextPattern == "delete"


def test_mcp_status_is_configured() -> None:
    status = MCPService(services.settings).status()

    assert status.configured is True
    assert status.activeClientId == "playwright"
    assert status.command == "npx"


def test_artifact_store_writes_json_and_jsonl(tmp_path: Path) -> None:
    store = ArtifactStore(tmp_path)

    store.write_json("artifacts/config/project.config.json", {"schemaVersion": "1.0.0"})
    store.append_jsonl("logs/run.events.jsonl", {"message": "hello"})

    assert store.read_json("artifacts/config/project.config.json")["schemaVersion"] == "1.0.0"
    assert store.exists("logs/run.events.jsonl")
    assert len(store.list_files()) == 1


@pytest.mark.anyio
async def test_fake_worker_creates_declared_artifacts(tmp_path: Path) -> None:
    stage = StageRegistry().get("configure-project")
    store = ArtifactStore(tmp_path)
    context = RunContext(
        run_id="run-test-001",
        stage_id=stage.id,
        project_root=tmp_path,
        run_dir=tmp_path,
        artifact_dir=tmp_path / "artifacts",
        log_dir=tmp_path / "logs",
        options={"projectName": "Unit Test Project"},
        artifact_store=store,
        logger=RunLogger(store, "run-test-001", stage.id),
    )

    result = await FakeStageWorker(stage).run(context)

    assert result.status == StageStatus.completed
    assert "artifacts/config/project.config.json" in result.artifacts
    assert store.read_json("artifacts/config/project.config.json")["projectName"] == "Unit Test Project"
