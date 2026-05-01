"""Deep integration tests — exercises full pipeline paths end-to-end.

Covers: executor flow, API routes, artifact store edge cases, model router,
run listing/detail, config round-trips, schema validation, and the
latest_stage_statuses multi-stage bug fix.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from app.core.artifact_store import ArtifactStore
from app.core.config import AppSettings
from app.core.logging import RunLogger
from app.core.run_context import RunContext
from app.main import app
from app.providers.ai.fake_provider import FakeProvider
from app.providers.ai.router import ModelRouter
from app.schemas.model import ModelConfig
from app.schemas.run import StageRunRequest, WorkerResult
from app.schemas.stage import StageStatus
from app.stages.executor import StageExecutor, read_run_status
from app.stages.registry import StageRegistry


@pytest.fixture
def anyio_backend() -> str:
    return "asyncio"


def _settings_for(root: Path) -> AppSettings:
    return AppSettings(
        app_name="Test", project_root=root,
        config_dir=root / "config", runs_dir=root / "runs",
        generated_tests_dir=root / "generated-tests",
        systems_config_path=root / "config" / "systems.json",
        model_profiles_config_path=root / "config" / "model.profiles.json",
        mcp_config_path=root / "config" / "mcp.json",
        cors_origins=(),
    )


# ═══════════════════════════════════════════════════════════════
# Executor full flow
# ═══════════════════════════════════════════════════════════════

class TestExecutorFullFlow:
    @pytest.mark.anyio
    async def test_run_creates_dirs_and_artifacts(self, workspace_tmp_path: Path) -> None:
        settings = _settings_for(workspace_tmp_path)
        settings.runs_dir.mkdir(parents=True)
        executor = StageExecutor(settings, StageRegistry())
        resp = await executor.run_stage(
            "configure-project",
            StageRunRequest(projectId="test", options={}),
        )
        assert resp.status == StageStatus.completed
        run_dir = Path(resp.runDir)
        assert (run_dir / "run.status.json").exists()
        assert (run_dir / "run.request.json").exists()
        assert (run_dir / "logs" / "run.events.jsonl").exists()

    @pytest.mark.anyio
    async def test_failed_stage_records_error(self, workspace_tmp_path: Path) -> None:
        settings = _settings_for(workspace_tmp_path)
        settings.runs_dir.mkdir(parents=True)
        executor = StageExecutor(settings, StageRegistry())
        # connect-playwright-mcp depends on configure-project → ValueError
        with pytest.raises(ValueError, match="configure-project"):
            await executor.run_stage(
                "connect-playwright-mcp",
                StageRunRequest(projectId="test", options={}),
            )


# ═══════════════════════════════════════════════════════════════
# latest_stage_statuses multi-stage fix
# ═══════════════════════════════════════════════════════════════

class TestLatestStageStatuses:
    def test_reads_all_stages_not_just_first(self, workspace_tmp_path: Path) -> None:
        runs_dir = workspace_tmp_path / "runs"
        run_dir = runs_dir / "run-test-001"
        run_dir.mkdir(parents=True)
        (run_dir / "run.status.json").write_text(json.dumps({
            "schemaVersion": "1.0.0", "artifactType": "run-status",
            "runId": "run-test-001", "status": "completed",
            "startedAt": "2026-05-01T00:00:00Z",
            "completedAt": "2026-05-01T00:02:00Z",
            "stages": [
                {"stageId": "configure-project", "status": "completed",
                 "startedAt": "2026-05-01T00:00:00Z", "completedAt": "2026-05-01T00:01:00Z"},
                {"stageId": "connect-playwright-mcp", "status": "completed",
                 "startedAt": "2026-05-01T00:01:00Z", "completedAt": "2026-05-01T00:02:00Z"},
            ],
        }), encoding="utf-8")

        from app.services.platform import PlatformServices
        settings = _settings_for(workspace_tmp_path)
        svc = PlatformServices.__new__(PlatformServices)
        # Use object.__setattr__ since AppSettings is frozen
        object.__setattr__(settings, "runs_dir", runs_dir)
        svc.settings = settings
        svc.registry = StageRegistry()

        latest = svc.latest_stage_statuses()
        assert "configure-project" in latest, "First stage must be found"
        assert "connect-playwright-mcp" in latest, "Second stage must also be found"


# ═══════════════════════════════════════════════════════════════
# ArtifactStore edge cases
# ═══════════════════════════════════════════════════════════════

class TestArtifactStoreEdgeCases:
    def test_path_traversal_blocked(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        with pytest.raises(ValueError, match="escapes"):
            store.write_json("../../etc/passwd", {"hack": True})

    def test_read_nonexistent_raises(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        with pytest.raises(FileNotFoundError):
            store.read_json("nonexistent.json")

    def test_exists_false_for_missing(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        assert not store.exists("missing.json")

    def test_list_files_empty_dir(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        assert store.list_files() == []

    def test_write_text_and_read_back(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        store.write_text("artifacts/test.md", "# Hello\nWorld")
        assert store.exists("artifacts/test.md")
        files = store.list_files()
        assert len(files) == 1
        assert files[0]["path"] == "artifacts/test.md"

    def test_append_jsonl_multiple(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        store.append_jsonl("logs/events.jsonl", {"event": 1})
        store.append_jsonl("logs/events.jsonl", {"event": 2})
        path = workspace_tmp_path / "logs" / "events.jsonl"
        lines = [json.loads(l) for l in path.read_text("utf-8").strip().splitlines()]
        assert len(lines) == 2
        assert lines[0]["event"] == 1
        assert lines[1]["event"] == 2


# ═══════════════════════════════════════════════════════════════
# ModelRouter integration
# ═══════════════════════════════════════════════════════════════

class TestModelRouter:
    @pytest.mark.anyio
    async def test_generate_text_with_fake(self, workspace_tmp_path: Path) -> None:
        store = ArtifactStore(workspace_tmp_path)
        context = RunContext(
            run_id="r1", stage_id="s1", project_root=workspace_tmp_path,
            run_dir=workspace_tmp_path, artifact_dir=workspace_tmp_path / "a",
            log_dir=workspace_tmp_path / "l", artifact_store=store,
            logger=RunLogger(store, "r1", "s1"),
        )
        config = ModelConfig.model_validate({
            "schemaVersion": "1.0.0",
            "activeProfiles": {
                "test": {"provider": "fake", "model": "fake-m", "supportsJson": True}
            },
        })
        router = ModelRouter(config, {"fake": FakeProvider()}, context)
        text = await router.generate_text(
            "test", system_prompt="sys", user_prompt="hello",
        )
        assert "Fake response" in text
        log_path = workspace_tmp_path / "logs" / "model.calls.jsonl"
        assert log_path.exists()
        entry = json.loads(log_path.read_text("utf-8").strip())
        assert entry["status"] == "success"
        assert entry["profileId"] == "test"

    @pytest.mark.anyio
    async def test_generate_json_with_fake(self) -> None:
        config = ModelConfig.model_validate({
            "schemaVersion": "1.0.0",
            "activeProfiles": {
                "test": {"provider": "fake", "model": "fake-m", "supportsJson": True}
            },
        })
        router = ModelRouter(config, {"fake": FakeProvider()})
        result = await router.generate_json(
            "test", system_prompt="sys", user_prompt="hello",
            json_schema={"type": "object"},
        )
        assert isinstance(result, dict)
        assert result["provider"] == "fake"

    def test_unknown_profile_raises(self) -> None:
        config = ModelConfig.model_validate({
            "schemaVersion": "1.0.0", "activeProfiles": {},
        })
        router = ModelRouter(config, {})
        with pytest.raises(KeyError, match="Unknown model profile"):
            router.get_profile("nonexistent")


# ═══════════════════════════════════════════════════════════════
# API route integration
# ═══════════════════════════════════════════════════════════════

class TestAPIRoutes:
    def test_health_endpoint(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/health")
        assert resp.status_code == 200

    def test_stages_list(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/stages")
        assert resp.status_code == 200
        data = resp.json()
        assert "stages" in data
        assert len(data["stages"]) >= 10

    def test_stage_detail_found(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/stages/configure-project")
        assert resp.status_code == 200
        assert resp.json()["stage"]["id"] == "configure-project"

    def test_stage_detail_not_found(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/stages/nonexistent-stage")
        assert resp.status_code == 404

    def test_runs_list(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/runs")
        assert resp.status_code == 200
        assert "runs" in resp.json()

    def test_run_not_found(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/runs/nonexistent-run-id")
        assert resp.status_code == 404

    def test_systems_list(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/systems")
        assert resp.status_code == 200

    def test_active_system(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/systems/active")
        assert resp.status_code == 200
        assert resp.json()["system"]["id"] == "asas-lms-staging"

    def test_models_config(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/models/config")
        assert resp.status_code == 200
        assert "activeProfiles" in resp.json()

    def test_mcp_status(self) -> None:
        client = TestClient(app)
        resp = client.get("/api/mcp/status")
        assert resp.status_code == 200
        assert resp.json()["configured"] is True

    def test_cancel_run_stub(self) -> None:
        client = TestClient(app)
        resp = client.post("/api/runs/any-id/cancel")
        assert resp.status_code == 200
        assert resp.json()["status"] == "not_supported"

    def test_fake_provider_test(self) -> None:
        client = TestClient(app)
        resp = client.post("/api/models/providers/fake/test")
        assert resp.status_code == 200
        assert resp.json()["status"] == "ok"

    def test_unknown_provider_test(self) -> None:
        client = TestClient(app)
        resp = client.post("/api/models/providers/openai/test")
        assert resp.status_code == 200
        assert resp.json()["status"] == "not_implemented"


# ═══════════════════════════════════════════════════════════════
# Config round-trip
# ═══════════════════════════════════════════════════════════════

class TestConfigRoundTrip:
    def test_model_config_write_read(self, workspace_tmp_path: Path) -> None:
        from app.core.config_files import read_model, write_model
        path = workspace_tmp_path / "model.profiles.json"
        config = ModelConfig.model_validate({
            "schemaVersion": "1.0.0",
            "activeProfiles": {
                "test": {"provider": "fake", "model": "m", "supportsJson": True}
            },
        })
        write_model(path, config)
        loaded = read_model(path, ModelConfig, {})
        assert loaded.activeProfiles["test"].provider == "fake"

    def test_read_model_fallback(self, workspace_tmp_path: Path) -> None:
        from app.core.config_files import read_model
        path = workspace_tmp_path / "nonexistent.json"
        fallback = {"schemaVersion": "1.0.0", "activeProfiles": {}}
        loaded = read_model(path, ModelConfig, fallback)
        assert loaded.schemaVersion == "1.0.0"


# ═══════════════════════════════════════════════════════════════
# RunContext guards
# ═══════════════════════════════════════════════════════════════

class TestRunContext:
    def test_store_raises_if_not_set(self) -> None:
        ctx = RunContext(
            run_id="r", stage_id="s", project_root=Path("."),
            run_dir=Path("."), artifact_dir=Path("."), log_dir=Path("."),
        )
        with pytest.raises(RuntimeError, match="artifact_store"):
            _ = ctx.store

    def test_log_raises_if_not_set(self) -> None:
        ctx = RunContext(
            run_id="r", stage_id="s", project_root=Path("."),
            run_dir=Path("."), artifact_dir=Path("."), log_dir=Path("."),
        )
        with pytest.raises(RuntimeError, match="logger"):
            _ = ctx.log


# ═══════════════════════════════════════════════════════════════
# Schema validation
# ═══════════════════════════════════════════════════════════════

class TestSchemaValidation:
    def test_worker_result_accepts_all_statuses(self) -> None:
        for status in StageStatus:
            result = WorkerResult(status=status)
            assert result.status == status

    def test_stage_registry_all_stages_have_required_fields(self) -> None:
        registry = StageRegistry()
        for stage in registry.list():
            assert stage.id, "Stage must have an id"
            assert stage.name, "Stage must have a name"
            assert isinstance(stage.dependsOn, list)

    def test_stage_dependencies_reference_valid_stages(self) -> None:
        registry = StageRegistry()
        all_ids = {s.id for s in registry.list()}
        for stage in registry.list():
            for dep in stage.dependsOn:
                assert dep in all_ids, (
                    f"Stage '{stage.id}' depends on '{dep}' which doesn't exist"
                )
