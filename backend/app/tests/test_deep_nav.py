from __future__ import annotations

from pathlib import Path

from fastapi.testclient import TestClient

from app.api import routes_discovery
from app.core.artifact_store import ArtifactStore
from app.core.logging import RunLogger
from app.core.run_context import RunContext
from app.discovery.safe_action_classifier import SafeActionClassifier
from app.discovery.snapshot_parser import (
    local_context_for_ref,
    observation_from_snapshot,
    parse_active_tab,
    parse_modals,
    parse_refs,
)
from app.discovery.state_tracker import StateTracker, compute_state_key
from app.main import app
from app.schemas.discovery import (
    DOMObservation,
    DOMObservationsArtifact,
    DiscoveryProgress,
    SnapshotIndexArtifact,
)
from app.services.platform import services
from app.workers.runtime_discovery import RuntimeDiscoveryWorker


SNAPSHOT = (
    "### Page\n"
    "- Page URL: https://training-lms-fe.nawahtech.com/ar/dashboard\n"
    "- Page Title: Dashboard\n"
    "### Snapshot\n"
    "```yaml\n"
    '- navigation \"Main Navigation\" [ref=e5]:\n'
    '  - link \"Dashboard\" [ref=e10]\n'
    '  - link \"Courses\" [ref=e12]\n'
    '  - link \"Users\" [ref=e14]\n'
    '  - link \"Reports\" [ref=e16]\n'
    '  - link \"Settings\" [ref=e18]\n'
    '- heading \"Welcome to Dashboard\" [level=1] [ref=e20]\n'
    '- tab \"Active Courses\" [selected] [ref=e30]\n'
    '- tab \"Recent Users\" [ref=e32]\n'
    '- button \"Create Course\" [ref=e40]\n'
    '- button \"Export\" [ref=e42]\n'
    '- row \"Inactive Course\"\n'
    '  - button \"Delete Selected\" [ref=e44]\n'
    '- table \"Courses\"\n'
    '- dialog \"Confirm Delete\" [ref=e48]\n'
    '- menuitem \"Profile\" [ref=e50]\n'
    '- menuitem \"Logout\" [ref=e52]\n'
    "```"
)


def test_snapshot_parser_extracts_navigable_refs() -> None:
    refs = parse_refs(SNAPSHOT)

    assert len(refs.links) == 5
    assert len(refs.buttons) == 3
    assert len(refs.tabs) == 2
    assert len(refs.menuitems) == 2
    assert len(refs.navigable_elements) == 12
    assert refs.navigable_elements[0] == ("Dashboard", "e10", "link")
    assert parse_active_tab(SNAPSHOT) == "Active Courses"
    assert parse_modals(SNAPSHOT) == [{"label": "Confirm Delete", "role": "dialog"}]
    assert "Inactive Course" in local_context_for_ref(SNAPSHOT, "e44")


def test_observation_builder_matches_schema() -> None:
    obs = observation_from_snapshot(
        state_id="TEST",
        role_id="admin",
        snapshot_text=SNAPSHOT,
        raw_snapshot_path="test.md",
    )

    validated = DOMObservation.model_validate(obs)
    assert validated.url == "https://training-lms-fe.nawahtech.com/ar/dashboard"
    assert "Welcome to Dashboard" in validated.headings
    assert len(validated.visibleActions) == 10
    assert len(validated.tabs) == 2
    assert validated.tabs[0]["label"] == "Active Courses"
    assert validated.modals[0]["label"] == "Confirm Delete"
    assert "Main Navigation" in validated.navigationRegions
    assert len(validated.tables) == 1


def test_state_key_strips_language_and_uses_tab_modal_context() -> None:
    key_en = compute_state_key(url="https://x.com/en/tasks", headings=["Tasks"], role_id="admin")
    key_ar = compute_state_key(url="https://x.com/ar/tasks", headings=["Tasks"], role_id="admin")
    tab_key = compute_state_key(
        url="https://x.com/ar/tasks",
        headings=["Tasks"],
        role_id="admin",
        active_tab="Archived",
    )
    modal_key = compute_state_key(
        url="https://x.com/ar/tasks",
        headings=["Tasks"],
        role_id="admin",
        modal="Confirm Delete",
    )

    assert key_en == key_ar
    assert key_en.startswith("STATE-TASKS-")
    assert tab_key != key_ar
    assert modal_key != key_ar


def test_state_tracker_enforces_budget_and_explored_refs() -> None:
    tracker = StateTracker(max_depth=3, max_visits_per_state=2, max_total_states=5, max_total_actions=2)

    allowed, _ = tracker.should_visit("S1", 0)
    assert allowed
    tracker.register_state("S1", "/page1", 0)
    tracker.register_state("S1", "/page1", 0)

    allowed, reason = tracker.should_visit("S1", 0)
    assert not allowed
    assert "max times" in reason

    allowed, reason = tracker.should_visit("S-NEW", 4)
    assert not allowed
    assert "Max depth" in reason

    tracker.increment_action()
    tracker.increment_action()
    should_stop, reason = tracker.should_stop()
    assert should_stop
    assert "Action budget" in reason

    tracker.mark_explored("S1", "e10")
    assert tracker.is_explored("S1", "e10")
    assert not tracker.is_explored("S1", "e20")


def test_safety_classifier_blocks_unknown_and_requires_confirmation() -> None:
    classifier = SafeActionClassifier(
        safe_mode=True,
        blocked_patterns=["logout", "publish"],
        conditional_rules=[
            {
                "actionTextPattern": "delete",
                "allowWhenTextPattern": "inactive",
                "description": "Allow delete only for inactive items",
            }
        ],
    )

    assert classifier.classify("Logout", element_type="menuitem").decision == "blocked"
    assert classifier.classify("Export", element_type="button").decision == "allowed"
    assert classifier.classify("News", element_type="link").decision == "allowed"
    assert classifier.classify("Save", element_type="button").decision == "requires_confirmation"
    assert classifier.classify("Launch", element_type="button").decision == "unknown"


def test_conditional_rules_use_local_context_not_page_context() -> None:
    classifier = SafeActionClassifier(
        safe_mode=True,
        blocked_patterns=[],
        conditional_rules=[
            {
                "actionTextPattern": "delete",
                "allowWhenTextPattern": "inactive",
                "description": "Only inactive delete is allowed.",
            }
        ],
    )

    # Legacy context param works alone
    assert classifier.classify("Delete", context="inactive item elsewhere").decision == "allowed"
    # Passing both context and local_context now raises ValueError
    import pytest
    with pytest.raises(ValueError, match="not both"):
        classifier.classify(
            "Delete",
            context="inactive item elsewhere on the page",
            local_context="active item row",
        )
    # local_context alone works and is the preferred path
    assert classifier.classify("Delete", local_context="inactive item row").decision == "allowed"
    assert classifier.classify("Delete", local_context="active item row").decision == "blocked"


def test_discovery_artifact_schemas_validate() -> None:
    obs = observation_from_snapshot(
        state_id="STATE-DASHBOARD",
        role_id="admin",
        snapshot_text=SNAPSHOT,
        raw_snapshot_path="artifacts/discovery/snapshots/state-dashboard.snapshot.md",
    )

    observations = DOMObservationsArtifact.model_validate(
        {
            "schemaVersion": "1.0.0",
            "artifactType": "dom-observations",
            "runId": "run-test",
            "producer": "discover-app",
            "observations": [obs],
        }
    )
    snapshot_index = SnapshotIndexArtifact.model_validate(
        {
            "schemaVersion": "1.0.0",
            "artifactType": "snapshot-index",
            "runId": "run-test",
            "producer": "discover-app",
            "snapshots": [
                {
                    "stateId": "STATE-LOGIN",
                    "url": "https://training-lms-fe.nawahtech.com/",
                    "path": "artifacts/discovery/snapshots/state-login.snapshot.md",
                    "phase": "login",
                }
            ],
        }
    )

    assert observations.observations[0].stateId == "STATE-DASHBOARD"
    assert snapshot_index.snapshots[0].phase == "login"


def test_discovery_progress_writer_persists_schema(workspace_tmp_path: Path) -> None:
    store = ArtifactStore(workspace_tmp_path)
    context = RunContext(
        run_id="run-test-progress",
        stage_id="discover-app",
        project_root=workspace_tmp_path,
        run_dir=workspace_tmp_path,
        artifact_dir=workspace_tmp_path / "artifacts",
        log_dir=workspace_tmp_path / "logs",
        options={},
        artifact_store=store,
        logger=RunLogger(store, "run-test-progress", "discover-app"),
    )

    RuntimeDiscoveryWorker(services.settings)._write_progress(
        context,
        status="running",
        current_url="https://example.test/dashboard",
        discovered_pages=2,
        discovered_locators=12,
        blocked_actions=1,
        current_action="captured Dashboard",
        latest_snapshot_summary="Dashboard",
        warnings=["sample warning"],
    )

    payload = store.read_json("artifacts/discovery/discovery.progress.json")
    progress = DiscoveryProgress.model_validate(payload)
    assert progress.runId == "run-test-progress"
    assert progress.discoveredPages == 2
    assert progress.warnings == ["sample warning"]


def test_discovery_progress_endpoint_success_and_404(monkeypatch) -> None:
    client = TestClient(app)

    def fake_get_artifact(run_id: str, artifact_path: str):
        if run_id == "missing":
            raise FileNotFoundError(run_id)
        assert artifact_path == "artifacts/discovery/discovery.progress.json"
        return {
            "runId": run_id,
            "status": "completed",
            "currentUrl": "/dashboard",
            "discoveredPages": 3,
            "discoveredLocators": 20,
            "blockedActions": 2,
            "currentAction": "completed",
            "warnings": [],
            "errors": [],
            "artifacts": [],
            "metadata": {},
        }

    monkeypatch.setattr(routes_discovery.services, "get_artifact", fake_get_artifact)

    response = client.get("/api/discovery/runs/run-ok/progress")
    assert response.status_code == 200
    assert response.json()["discoveredPages"] == 3

    missing_response = client.get("/api/discovery/runs/missing/progress")
    assert missing_response.status_code == 404
