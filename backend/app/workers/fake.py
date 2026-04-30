from __future__ import annotations

import asyncio
from typing import Any

from app.core.ids import utc_timestamp
from app.core.paths import artifact_path_for
from app.core.run_context import RunContext
from app.schemas.run import WorkerResult
from app.schemas.stage import StageDefinition, StageStatus
from app.workers.base import BaseWorker


class FakeStageWorker(BaseWorker):
    def __init__(self, stage: StageDefinition) -> None:
        self.stage = stage
        self.stage_id = stage.id

    async def run(self, context: RunContext) -> WorkerResult:
        context.log.event("info", f"Starting fake execution for {self.stage.name}")
        await asyncio.sleep(0.15)

        artifacts: list[str] = []
        for output_name in self.stage.outputs:
            relative_path = artifact_path_for(output_name)
            if output_name.endswith(".jsonl"):
                context.store.append_jsonl(
                    relative_path,
                    self._event_payload(context, output_name),
                )
            elif output_name.endswith(".ts"):
                context.store.write_text(
                    relative_path,
                    "// Placeholder artifact written by fake stage execution.\n",
                )
            else:
                context.store.write_json(
                    relative_path,
                    self._json_payload(context, output_name),
                )
            artifacts.append(relative_path)

        result_path = f"artifacts/stages/{self.stage.id}.result.json"
        context.store.write_json(
            result_path,
            {
                "schemaVersion": "1.0.0",
                "artifactType": "stage-result",
                "runId": context.run_id,
                "generatedAt": utc_timestamp(),
                "producer": self.stage.id,
                "source": [],
                "data": {
                    "stageId": self.stage.id,
                    "stageName": self.stage.name,
                    "mode": "fake-worker",
                    "message": "Placeholder execution completed. Real worker logic comes in later versions.",
                },
            },
        )
        artifacts.append(result_path)

        context.log.event(
            "info",
            f"Completed fake execution for {self.stage.name}",
            {"artifactCount": len(artifacts)},
        )
        return WorkerResult(status=StageStatus.completed, artifacts=artifacts)

    def _event_payload(self, context: RunContext, output_name: str) -> dict[str, Any]:
        return {
            "timestamp": utc_timestamp(),
            "runId": context.run_id,
            "stageId": self.stage.id,
            "artifact": output_name,
            "result": "placeholder",
        }

    def _json_payload(self, context: RunContext, output_name: str) -> dict[str, Any]:
        if output_name == "project.config.json":
            system = context.options.get("targetSystem", {})
            return {
                "schemaVersion": "1.0.0",
                "systemId": system.get("id", "default"),
                "projectName": system.get(
                    "name", context.options.get("projectName", "Default QA Project")
                ),
                "environment": system.get("environment", context.options.get("environment", "local")),
                "baseUrl": system.get(
                    "baseUrl", context.options.get("baseUrl", "http://localhost:3000")
                ),
                "generatedTestsPath": system.get("generatedTestsPath", "generated-tests"),
                "runsPath": system.get("runsPath", "runs"),
            }

        if output_name == "model.config.json":
            return context.options.get(
                "modelConfig",
                {
                    "schemaVersion": "1.0.0",
                    "activeProfiles": {
                        "discovery_reasoning": {
                            "provider": "fake",
                            "model": "fake-discovery-reasoning",
                        }
                    },
                },
            )

        if output_name == "roles.auth.json":
            roles = context.options.get("targetSystem", {}).get("roles", [])
            return {
                "schemaVersion": "1.0.0",
                "roles": [
                    {
                        "roleId": role.get("roleId"),
                        "displayName": role.get("displayName"),
                        "homePath": role.get("homePath", "/"),
                        "storageStatePath": role.get("storageStatePath"),
                        "enabled": role.get("enabled", True),
                    }
                    for role in roles
                ],
            }

        if output_name == "session.inventory.json":
            roles = context.options.get("targetSystem", {}).get("roles", [])
            return {
                "schemaVersion": "1.0.0",
                "sessions": [
                    {
                        "roleId": role.get("roleId"),
                        "storageStatePath": role.get("storageStatePath"),
                        "status": "not_created",
                        "authMode": "env_credentials",
                    }
                    for role in roles
                ],
            }

        if output_name == "exploration.policy.json":
            policy = context.options.get("targetSystem", {}).get("discoveryPolicy")
            if policy:
                return policy

        return {
            "schemaVersion": "1.0.0",
            "artifactType": output_name.removesuffix(".json"),
            "runId": context.run_id,
            "generatedAt": utc_timestamp(),
            "producer": self.stage.id,
            "source": [],
            "data": {
                "placeholder": True,
                "stageId": self.stage.id,
                "stageName": self.stage.name,
                "message": "This artifact is a scaffold placeholder for the planned stage output.",
            },
        }
