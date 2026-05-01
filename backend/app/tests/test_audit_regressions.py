"""Regression tests for all bugs identified in the full codebase audit.

Each test targets a specific bug ID from the audit report:
  P0-2.1  Race condition in generate_run_id
  P0-2.2  Discovery timeout using health-check timeout
  P0-2.3  _write_run_status overwrites multi-stage data
  P1-2.4  _normalise_route strips valid path segments
  P1-2.5  observation_from_snapshot returns raw dict, not model
  P1-2.6  PlatformServices eager singleton crashes on bad config
  P1-2.7  Classifier silently ignores context when local_context given
"""
from __future__ import annotations

import json
import shutil
import uuid
from pathlib import Path
from typing import Any

import pytest


# ═══════════════════════════════════════════════════════════════════
# P0-2.1  generate_run_id race condition
# ═══════════════════════════════════════════════════════════════════

class TestRunIdUniqueness:
    """Verify that generate_run_id produces unique IDs without filesystem scan."""

    def test_unique_ids(self, workspace_tmp_path: Path) -> None:
        """Two calls must always produce different IDs."""
        from app.core.ids import generate_run_id

        id_a = generate_run_id(workspace_tmp_path)
        id_b = generate_run_id(workspace_tmp_path)
        assert id_a != id_b, f"IDs must be unique: {id_a} == {id_b}"

    def test_format(self, workspace_tmp_path: Path) -> None:
        """ID format must be run-YYYY-MM-DD-<hex>."""
        import re
        from app.core.ids import generate_run_id

        run_id = generate_run_id(workspace_tmp_path)
        assert re.match(r"^run-\d{4}-\d{2}-\d{2}-[a-f0-9]{8}$", run_id), (
            f"Unexpected format: {run_id}"
        )

    def test_no_filesystem_scan(self, workspace_tmp_path: Path) -> None:
        """ID generation must not depend on existing directory count."""
        from app.core.ids import generate_run_id

        # Create some existing run dirs
        for i in range(5):
            (workspace_tmp_path / f"run-2026-05-01-{i:03d}").mkdir()

        id_a = generate_run_id(workspace_tmp_path)
        id_b = generate_run_id(workspace_tmp_path)
        # Both should be unique hex, not "run-2026-05-01-006"
        assert id_a != id_b
        # Should not end in sequential digits
        suffix_a = id_a.rsplit("-", 1)[-1]
        assert not suffix_a.isdigit(), "Run ID should use UUID hex, not sequential int"

    def test_bulk_uniqueness(self, workspace_tmp_path: Path) -> None:
        """1000 IDs must all be unique (simulates concurrent access)."""
        from app.core.ids import generate_run_id

        ids = {generate_run_id(workspace_tmp_path) for _ in range(1000)}
        assert len(ids) == 1000, f"Duplicate IDs in 1000 generations"


# ═══════════════════════════════════════════════════════════════════
# P0-2.2  Discovery timeout
# ═══════════════════════════════════════════════════════════════════

class TestDiscoveryTimeout:
    """Verify that discovery uses a separate, longer timeout."""

    def test_mcp_config_has_discovery_timeout(self) -> None:
        """MCPClientConfig must have discoveryTimeoutMs field."""
        from app.schemas.mcp import MCPClientConfig

        config = MCPClientConfig(
            id="test", displayName="Test", command="echo"
        )
        assert hasattr(config, "discoveryTimeoutMs")
        assert config.discoveryTimeoutMs > config.timeoutMs, (
            f"discoveryTimeoutMs ({config.discoveryTimeoutMs}) must be > "
            f"timeoutMs ({config.timeoutMs})"
        )

    def test_default_discovery_timeout_is_10_minutes(self) -> None:
        """Default discoveryTimeoutMs should be 600000 (10 minutes)."""
        from app.schemas.mcp import MCPClientConfig

        config = MCPClientConfig(
            id="test", displayName="Test", command="echo"
        )
        assert config.discoveryTimeoutMs == 600000

    def test_health_check_timeout_unchanged(self) -> None:
        """Health check should still use the shorter timeoutMs."""
        from app.schemas.mcp import MCPClientConfig

        config = MCPClientConfig(
            id="test", displayName="Test", command="echo"
        )
        assert config.timeoutMs == 45000


# ═══════════════════════════════════════════════════════════════════
# P0-2.3  _write_run_status multi-stage merge
# ═══════════════════════════════════════════════════════════════════

class TestRunStatusMerge:
    """Verify run.status.json preserves all stage entries."""

    def _make_store(self, workspace_tmp_path: Path) -> Any:
        from app.core.artifact_store import ArtifactStore
        return ArtifactStore(workspace_tmp_path)

    def _make_executor(self) -> Any:
        from app.stages.executor import StageExecutor
        from app.stages.registry import StageRegistry
        return StageExecutor.__new__(StageExecutor)

    def test_first_write_creates_new_status(self, workspace_tmp_path: Path) -> None:
        """First status write creates new file with one stage entry."""
        store = self._make_store(workspace_tmp_path)
        executor = self._make_executor()

        from app.schemas.stage import StageStatus
        executor._write_run_status(
            store,
            run_id="run-001",
            stage_id="configure-project",
            status=StageStatus.completed,
            started_at="2026-05-01T00:00:00Z",
            completed_at="2026-05-01T00:01:00Z",
            target_system_id="test-sys",
        )

        status = store.read_json("run.status.json")
        assert len(status["stages"]) == 1
        assert status["stages"][0]["stageId"] == "configure-project"

    def test_second_write_preserves_first_stage(self, workspace_tmp_path: Path) -> None:
        """Writing a second stage must preserve the first stage entry."""
        store = self._make_store(workspace_tmp_path)
        executor = self._make_executor()

        from app.schemas.stage import StageStatus

        # Write first stage
        executor._write_run_status(
            store,
            run_id="run-001",
            stage_id="configure-project",
            status=StageStatus.completed,
            started_at="2026-05-01T00:00:00Z",
            completed_at="2026-05-01T00:01:00Z",
            target_system_id="test-sys",
        )
        # Write second stage
        executor._write_run_status(
            store,
            run_id="run-001",
            stage_id="connect-playwright-mcp",
            status=StageStatus.completed,
            started_at="2026-05-01T00:01:00Z",
            completed_at="2026-05-01T00:02:00Z",
            target_system_id="test-sys",
        )

        status = store.read_json("run.status.json")
        assert len(status["stages"]) == 2, (
            f"Expected 2 stages, got {len(status['stages'])}"
        )
        stage_ids = [s["stageId"] for s in status["stages"]]
        assert "configure-project" in stage_ids
        assert "connect-playwright-mcp" in stage_ids

    def test_update_existing_stage_replaces_entry(self, workspace_tmp_path: Path) -> None:
        """Re-writing the same stage must replace, not duplicate."""
        store = self._make_store(workspace_tmp_path)
        executor = self._make_executor()

        from app.schemas.stage import StageStatus

        # Write stage as running
        executor._write_run_status(
            store,
            run_id="run-001",
            stage_id="discover-app",
            status=StageStatus.running,
            started_at="2026-05-01T00:00:00Z",
            target_system_id="test-sys",
        )
        # Update same stage to completed
        executor._write_run_status(
            store,
            run_id="run-001",
            stage_id="discover-app",
            status=StageStatus.completed,
            started_at="2026-05-01T00:00:00Z",
            completed_at="2026-05-01T00:05:00Z",
            target_system_id="test-sys",
        )

        status = store.read_json("run.status.json")
        assert len(status["stages"]) == 1, "Should replace, not duplicate"
        assert status["stages"][0]["status"] == "completed"


# ═══════════════════════════════════════════════════════════════════
# P1-2.4  _normalise_route strips valid path segments
# ═══════════════════════════════════════════════════════════════════

class TestNormaliseRoute:
    """Verify that route normalisation only strips language codes."""

    def test_strips_known_language_code_ar(self) -> None:
        from app.discovery.state_tracker import _normalise_route
        assert _normalise_route("https://x.com/ar/dashboard") == "/dashboard"

    def test_strips_known_language_code_en(self) -> None:
        from app.discovery.state_tracker import _normalise_route
        assert _normalise_route("https://x.com/en/dashboard") == "/dashboard"

    def test_strips_locale_code_en_us(self) -> None:
        from app.discovery.state_tracker import _normalise_route
        assert _normalise_route("https://x.com/en-us/dashboard") == "/dashboard"

    def test_preserves_admin_path(self) -> None:
        """'/admin' is 5 chars and alphabetic — must NOT be stripped."""
        from app.discovery.state_tracker import _normalise_route
        result = _normalise_route("https://x.com/admin/dashboard")
        assert result == "/admin/dashboard", f"Got {result}"

    def test_preserves_users_path(self) -> None:
        """'/users' is 5 chars and alphabetic — must NOT be stripped."""
        from app.discovery.state_tracker import _normalise_route
        result = _normalise_route("https://x.com/users/list")
        assert result == "/users/list", f"Got {result}"

    def test_preserves_tasks_path(self) -> None:
        """'/tasks' is 5 chars and alphabetic — must NOT be stripped."""
        from app.discovery.state_tracker import _normalise_route
        result = _normalise_route("https://x.com/tasks")
        assert result == "/tasks", f"Got {result}"

    def test_preserves_api_path(self) -> None:
        from app.discovery.state_tracker import _normalise_route
        result = _normalise_route("https://x.com/api/v1/data")
        assert result == "/api/v1/data", f"Got {result}"

    def test_same_key_for_ar_and_en(self) -> None:
        """Language-prefixed paths should normalise to the same route."""
        from app.discovery.state_tracker import compute_state_key
        key_en = compute_state_key(url="https://x.com/en/tasks", headings=["Tasks"], role_id="admin")
        key_ar = compute_state_key(url="https://x.com/ar/tasks", headings=["Tasks"], role_id="admin")
        assert key_en == key_ar

    def test_admin_and_user_produce_different_keys(self) -> None:
        """/admin/dashboard and /user/dashboard must NOT produce the same key."""
        from app.discovery.state_tracker import compute_state_key
        key_admin = compute_state_key(url="https://x.com/admin/dashboard", headings=["Dash"], role_id="admin")
        key_user = compute_state_key(url="https://x.com/user/dashboard", headings=["Dash"], role_id="admin")
        assert key_admin != key_user, "Different paths must produce different keys"

    def test_root_path(self) -> None:
        from app.discovery.state_tracker import _normalise_route
        assert _normalise_route("https://x.com/") == "/"

    def test_empty_after_strip(self) -> None:
        """Stripping /ar from /ar should yield /."""
        from app.discovery.state_tracker import _normalise_route
        assert _normalise_route("https://x.com/ar") == "/"


# ═══════════════════════════════════════════════════════════════════
# P1-2.5  observation_from_snapshot returns Pydantic model
# ═══════════════════════════════════════════════════════════════════

class TestObservationModel:
    """Verify observation_from_snapshot returns DOMObservation, not dict."""

    SNAPSHOT = (
        "### Page\n"
        "- Page URL: https://example.com/dashboard\n"
        "- Page Title: Dashboard\n"
        "### Snapshot\n"
        "```yaml\n"
        '- link "Home" [ref=e10]\n'
        '- button "Save" [ref=e20]\n'
        '- heading "Welcome" [level=1] [ref=e30]\n'
        "```"
    )

    def test_returns_pydantic_model(self) -> None:
        from app.discovery.snapshot_parser import observation_from_snapshot
        from app.schemas.discovery import DOMObservation

        obs = observation_from_snapshot(
            state_id="TEST", role_id="admin",
            snapshot_text=self.SNAPSHOT, raw_snapshot_path="test.md",
        )
        assert isinstance(obs, DOMObservation), f"Expected DOMObservation, got {type(obs)}"

    def test_attribute_access(self) -> None:
        from app.discovery.snapshot_parser import observation_from_snapshot

        obs = observation_from_snapshot(
            state_id="TEST", role_id="admin",
            snapshot_text=self.SNAPSHOT, raw_snapshot_path="test.md",
        )
        # Attribute access should work
        assert obs.url == "https://example.com/dashboard"
        assert obs.pageTitle == "Dashboard"
        assert obs.stateId == "TEST"
        assert obs.roleId == "admin"

    def test_model_dump(self) -> None:
        """model_dump() must produce a serializable dict."""
        from app.discovery.snapshot_parser import observation_from_snapshot

        obs = observation_from_snapshot(
            state_id="TEST", role_id="admin",
            snapshot_text=self.SNAPSHOT, raw_snapshot_path="test.md",
        )
        dumped = obs.model_dump()
        assert isinstance(dumped, dict)
        assert dumped["url"] == "https://example.com/dashboard"
        # Must be JSON-serializable
        json.dumps(dumped)

    def test_not_subscriptable_by_default(self) -> None:
        """DOMObservation is a Pydantic model, not a dict — [] should fail."""
        from app.discovery.snapshot_parser import observation_from_snapshot

        obs = observation_from_snapshot(
            state_id="TEST", role_id="admin",
            snapshot_text=self.SNAPSHOT, raw_snapshot_path="test.md",
        )
        with pytest.raises(TypeError):
            _ = obs["url"]  # type: ignore[index]


# ═══════════════════════════════════════════════════════════════════
# P1-2.6  PlatformServices lazy initialization
# ═══════════════════════════════════════════════════════════════════

class TestServicesLazyInit:
    """Verify that importing platform module does not eagerly init services."""

    def test_import_does_not_crash(self) -> None:
        """Module import must succeed even without config files.

        We can't fully isolate PlatformServices from the file system here,
        but we verify the _ServicesProxy exists and is not PlatformServices.
        """
        from app.services.platform import services, _ServicesProxy
        assert isinstance(services, _ServicesProxy)

    def test_get_services_returns_platform_services(self) -> None:
        """get_services() must return an actual PlatformServices instance."""
        from app.services.platform import get_services, PlatformServices
        svc = get_services()
        assert isinstance(svc, PlatformServices)

    def test_proxy_delegates_attributes(self) -> None:
        """_ServicesProxy must forward attribute access to PlatformServices."""
        from app.services.platform import services
        # registry is an attribute of PlatformServices
        assert hasattr(services, "registry")


# ═══════════════════════════════════════════════════════════════════
# P1-2.7  Classifier context vs local_context ambiguity
# ═══════════════════════════════════════════════════════════════════

class TestClassifierContextAmbiguity:
    """Verify that passing both context and local_context raises ValueError."""

    def _make_classifier(self) -> Any:
        from app.discovery.safe_action_classifier import SafeActionClassifier
        return SafeActionClassifier(
            safe_mode=True,
            blocked_patterns=["logout", "delete"],
            conditional_rules=[{
                "actionTextPattern": "delete",
                "allowWhenTextPattern": "inactive",
                "description": "Allow delete for inactive items",
            }],
        )

    def test_both_params_raises(self) -> None:
        """Passing both context and local_context must raise ValueError."""
        classifier = self._make_classifier()
        with pytest.raises(ValueError, match="not both"):
            classifier.classify(
                "Delete",
                "some context",
                local_context="other context",
            )

    def test_context_only_works(self) -> None:
        """Passing just context (legacy) should work."""
        classifier = self._make_classifier()
        result = classifier.classify("Delete", "item is inactive")
        assert result.decision == "allowed"

    def test_local_context_only_works(self) -> None:
        """Passing just local_context (preferred) should work."""
        classifier = self._make_classifier()
        result = classifier.classify("Delete", local_context="item is inactive")
        assert result.decision == "allowed"

    def test_neither_context_works(self) -> None:
        """Passing neither context should work (blocked by pattern)."""
        classifier = self._make_classifier()
        result = classifier.classify("Delete")
        assert result.decision == "blocked"

    def test_empty_context_with_local_context_is_ok(self) -> None:
        """Empty string context ('') + local_context should NOT raise."""
        classifier = self._make_classifier()
        # context="" (falsy) + local_context="..." should work
        result = classifier.classify("Delete", "", local_context="item is inactive")
        assert result.decision == "allowed"

    def test_blocked_patterns_still_work(self) -> None:
        classifier = self._make_classifier()
        assert classifier.classify("Logout").decision == "blocked"

    def test_safe_mode_unknown_action(self) -> None:
        classifier = self._make_classifier()
        result = classifier.classify("Save")
        assert result.decision == "requires_confirmation"
