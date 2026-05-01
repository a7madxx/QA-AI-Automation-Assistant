from __future__ import annotations

from app.core.ids import utc_timestamp
from app.core.run_context import RunContext
from app.providers.ai.fake_provider import FakeProvider
from app.providers.ai.gemini_provider import GeminiProvider
from app.providers.ai.router import ModelRouter
from app.schemas.model import ModelConfig
from app.schemas.run import WorkerResult
from app.schemas.stage import StageStatus
from app.workers.base import BaseWorker


class ConfigureModelsWorker(BaseWorker):
    stage_id = "configure-models"

    async def run(self, context: RunContext) -> WorkerResult:
        context.log.event("info", "Starting model configuration validation")

        model_config = ModelConfig.model_validate(
            context.options.get(
                "modelConfig",
                {
                    "schemaVersion": "1.0.0",
                    "activeProfiles": {
                        "fallback_local_fake": {
                            "provider": "fake",
                            "model": "fake-discovery-reasoning",
                            "supportsJson": True,
                        }
                    },
                },
            )
        )
        context.store.write_json(
            "artifacts/config/model.config.json",
            model_config.model_dump(),
        )

        router = ModelRouter(
            model_config,
            providers={
                "fake": FakeProvider(),
                "gemini": GeminiProvider(),
            },
            context=context,
        )
        smoke_profile_id = self._fake_profile_id(model_config)
        warnings: list[str] = []
        profile_results: list[dict[str, object]] = []

        if smoke_profile_id is None:
            warnings.append(
                "No fake model profile is configured, so the local smoke model call was skipped."
            )
        else:
            response = await router.generate_json(
                smoke_profile_id,
                system_prompt="You are validating the local model router wiring.",
                user_prompt="Return a minimal JSON object for a configure-models smoke test.",
                json_schema={
                    "type": "object",
                    "properties": {
                        "message": {"type": "string"},
                    },
                    "required": ["message"],
                },
                task="configure_models_smoke",
            )
            profile = model_config.activeProfiles[smoke_profile_id]
            profile_results.append(
                {
                    "profileId": smoke_profile_id,
                    "provider": profile.provider,
                    "model": profile.model,
                    "status": "ok",
                    "testType": "local_fake_smoke",
                    "responseKeys": sorted(response.keys()),
                }
            )

        artifact_path = "artifacts/config/model.connection.status.json"
        context.store.write_json(
            artifact_path,
            {
                "schemaVersion": "1.0.0",
                "artifactType": "model-connection-status",
                "runId": context.run_id,
                "generatedAt": utc_timestamp(),
                "producer": self.stage_id,
                "source": ["config/model.profiles.json"],
                "data": {
                    "status": "ok" if smoke_profile_id else "warning",
                    "profilesConfigured": len(model_config.activeProfiles),
                    "smokeProfileId": smoke_profile_id,
                    "profileResults": profile_results,
                    "modelCallLogPath": "logs/model.calls.jsonl"
                    if smoke_profile_id
                    else None,
                },
                "warnings": warnings,
            },
        )

        context.log.event(
            "info",
            "Model configuration validation completed",
            {
                "profilesConfigured": len(model_config.activeProfiles),
                "smokeProfileId": smoke_profile_id,
                "modelCallLogWritten": smoke_profile_id is not None,
            },
        )
        return WorkerResult(
            status=StageStatus.completed,
            artifacts=[
                "artifacts/config/model.config.json",
                artifact_path,
                *(
                    ["logs/model.calls.jsonl"]
                    if smoke_profile_id is not None
                    else []
                ),
            ],
            warnings=warnings,
        )

    def _fake_profile_id(self, model_config: ModelConfig) -> str | None:
        for profile_id, profile in model_config.activeProfiles.items():
            if profile.provider == "fake" and profile.active:
                return profile_id
        return None
