from __future__ import annotations

import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from app.api import routes_mcp, routes_models
from app.core.artifact_store import ArtifactStore
from app.core.config import AppSettings
from app.core.logging import RunLogger
from app.core.run_context import RunContext
from app.discovery.safe_action_classifier import SafeActionClassifier
from app.discovery.snapshot_parser import redact_snapshot_text
from app.main import app
from app.providers.ai.gemini_provider import _strip_markdown_json
from app.providers.mcp.playwright_mcp_client import PlaywrightMCPClient
from app.schemas.mcp import MCPClientConfig
from app.schemas.run import StageRunRequest
from app.schemas.stage import StageStatus
from app.services.mcp_service import MCPService
from app.services.platform import services
from app.stages.executor import StageExecutor
from app.stages.registry import StageRegistry
from app.workers.configure_models import ConfigureModelsWorker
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


def test_snapshot_redaction_removes_secrets() -> None:
    text = "textbox: admin@example.com password: 123456"

    redacted = redact_snapshot_text(text, ["admin@example.com", "123456"])

    assert "admin@example.com" not in redacted
    assert "123456" not in redacted
    assert redacted.count("[REDACTED]") == 2


def test_delete_is_allowed_only_for_inactive_context() -> None:
    classifier = SafeActionClassifier(
        safe_mode=True,
        blocked_patterns=["remove", "logout"],
        conditional_rules=[
            {
                "actionTextPattern": "delete",
                "allowWhenTextPattern": "inactive",
                "description": "Only inactive delete is allowed.",
            }
        ],
    )

    assert classifier.classify("Delete course", "active").decision == "blocked"
    assert classifier.classify("Delete course", "inactive").decision == "allowed"


def test_gemini_json_markdown_strip_handles_fenced_json() -> None:
    payload = _strip_markdown_json('```json\n{"ok": true}\n```')

    assert json.loads(payload) == {"ok": True}


def test_playwright_mcp_env_keeps_node_and_npm_vars(monkeypatch) -> None:
    monkeypatch.setenv("NODE_ENV", "test")
    monkeypatch.setenv("NPM_CONFIG_CACHE", "D:\\tmp\\npm-cache")
    monkeypatch.setenv("npm_config_user_agent", "npm/test")

    env = PlaywrightMCPClient(
        MCPClientConfig(
            id="playwright",
            displayName="Playwright",
            command="npx",
        ),
        Path("."),
    ).sanitized_env()

    assert env["NODE_ENV"] == "test"
    assert env["NPM_CONFIG_CACHE"] == "D:\\tmp\\npm-cache"
    assert "npm/test" in {
        env.get("npm_config_user_agent"),
        env.get("NPM_CONFIG_USER_AGENT"),
    }
    assert env["PLAYWRIGHT_MCP_HEADLESS"] == "0"


def test_artifact_store_writes_json_and_jsonl(workspace_tmp_path: Path) -> None:
    store = ArtifactStore(workspace_tmp_path)

    store.write_json("artifacts/config/project.config.json", {"schemaVersion": "1.0.0"})
    store.append_jsonl("logs/run.events.jsonl", {"message": "hello"})

    assert store.read_json("artifacts/config/project.config.json")["schemaVersion"] == "1.0.0"
    assert store.exists("logs/run.events.jsonl")
    assert len(store.list_files()) == 1


def test_config_update_endpoints_write_to_disk(
    workspace_tmp_path: Path,
    monkeypatch,
) -> None:
    settings = _settings_for(workspace_tmp_path)
    monkeypatch.setattr(routes_models.services, "settings", settings)
    monkeypatch.setattr(routes_models.services, "model_config", services.model_config)
    monkeypatch.setattr(routes_mcp.services, "settings", settings)
    client = TestClient(app)

    model_response = client.put(
        "/api/models/config",
        json={
            "schemaVersion": "1.0.0",
            "activeProfiles": {
                "local_fake": {
                    "provider": "fake",
                    "model": "fake-discovery-reasoning",
                    "supportsJson": True,
                }
            },
        },
    )
    mcp_response = client.put(
        "/api/mcp/config",
        json={
            "schemaVersion": "1.0.0",
            "activeClientId": "playwright",
            "clients": [
                {
                    "id": "playwright",
                    "displayName": "Playwright MCP",
                    "transport": "stdio",
                    "command": "npx",
                }
            ],
        },
    )

    assert model_response.status_code == 200
    assert mcp_response.status_code == 200
    assert settings.model_profiles_config_path.exists()
    assert settings.mcp_config_path.exists()


def _settings_for(root: Path) -> AppSettings:
    return AppSettings(
        app_name="Test QA Platform",
        project_root=root,
        config_dir=root / "config",
        runs_dir=root / "runs",
        generated_tests_dir=root / "generated-tests",
        systems_config_path=root / "config" / "systems.json",
        model_profiles_config_path=root / "config" / "model.profiles.json",
        mcp_config_path=root / "config" / "mcp.json",
        cors_origins=(),
    )


@pytest.mark.anyio
async def test_executor_blocks_stage_until_dependencies_complete(
    workspace_tmp_path: Path,
) -> None:
    executor = StageExecutor(_settings_for(workspace_tmp_path), StageRegistry())

    with pytest.raises(ValueError, match="configure-project"):
        await executor.run_stage(
            "connect-playwright-mcp",
            StageRunRequest(projectId="unit-test", options={}),
        )


@pytest.mark.anyio
async def test_fake_worker_creates_declared_artifacts(workspace_tmp_path: Path) -> None:
    stage = StageRegistry().get("configure-project")
    store = ArtifactStore(workspace_tmp_path)
    context = RunContext(
        run_id="run-test-001",
        stage_id=stage.id,
        project_root=workspace_tmp_path,
        run_dir=workspace_tmp_path,
        artifact_dir=workspace_tmp_path / "artifacts",
        log_dir=workspace_tmp_path / "logs",
        options={"projectName": "Unit Test Project"},
        artifact_store=store,
        logger=RunLogger(store, "run-test-001", stage.id),
    )

    result = await FakeStageWorker(stage).run(context)

    assert result.status == StageStatus.completed
    assert "artifacts/config/project.config.json" in result.artifacts
    assert store.read_json("artifacts/config/project.config.json")["projectName"] == "Unit Test Project"


@pytest.mark.anyio
async def test_configure_models_worker_writes_model_call_log(
    workspace_tmp_path: Path,
) -> None:
    store = ArtifactStore(workspace_tmp_path)
    context = RunContext(
        run_id="run-test-models",
        stage_id="configure-models",
        project_root=workspace_tmp_path,
        run_dir=workspace_tmp_path,
        artifact_dir=workspace_tmp_path / "artifacts",
        log_dir=workspace_tmp_path / "logs",
        options={
            "modelConfig": {
                "schemaVersion": "1.0.0",
                "activeProfiles": {
                    "local_fake": {
                        "provider": "fake",
                        "model": "fake-discovery-reasoning",
                        "supportsJson": True,
                    }
                },
            }
        },
        artifact_store=store,
        logger=RunLogger(store, "run-test-models", "configure-models"),
    )

    result = await ConfigureModelsWorker().run(context)

    assert result.status == StageStatus.completed
    assert "logs/model.calls.jsonl" in result.artifacts
    log_path = workspace_tmp_path / "logs" / "model.calls.jsonl"
    payload = json.loads(log_path.read_text(encoding="utf-8").strip())
    assert payload["runId"] == "run-test-models"
    assert payload["stageId"] == "configure-models"
    assert payload["profileId"] == "local_fake"
    assert payload["task"] == "configure_models_smoke"
