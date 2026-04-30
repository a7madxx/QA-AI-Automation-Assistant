from __future__ import annotations

from pathlib import Path


ARTIFACT_GROUPS: dict[str, str] = {
    "project.config.json": "config",
    "model.config.json": "config",
    "model.connection.status.json": "config",
    "mcp.connection.status.json": "integration",
    "roles.auth.json": "config",
    "session.inventory.json": "config",
    "exploration.policy.json": "discovery",
    "exploration.events.jsonl": "discovery",
    "snapshot.index.json": "discovery",
    "dom.observations.json": "discovery",
    "navigation.tree.json": "app-map",
    "route.observations.json": "app-map",
    "role.access.map.json": "app-map",
    "page.catalog.json": "app-map",
    "component.catalog.json": "app-map",
    "locator.registry.json": "locators",
    "locator.review.queue.json": "locators",
    "manual.locator.overrides.json": "locators",
    "codegen.raw.spec.ts": "codegen",
    "codegen.actions.json": "codegen",
    "codegen.locators.json": "codegen",
    "codegen.assertions.json": "codegen",
    "flow.seed.json": "codegen",
    "generation.plan.json": "generation",
    "generated.files.json": "generation",
    "validation.report.json": "validation",
    "test.request.json": "scenarios",
    "scenario.normalized.json": "scenarios",
    "scenario.issues.json": "scenarios",
    "scenario.mapping.json": "scenarios",
    "scenario.blockers.json": "scenarios",
    "execution.report.json": "execution",
    "drift.report.json": "drift",
}


def artifact_path_for(filename: str) -> str:
    group = ARTIFACT_GROUPS.get(filename, "stages")
    return (Path("artifacts") / group / filename).as_posix()
