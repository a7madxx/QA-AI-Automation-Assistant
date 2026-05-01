from __future__ import annotations

import time
from typing import Any

from app.core.ids import utc_timestamp
from app.core.run_context import RunContext
from app.providers.ai.base import AIProvider
from app.schemas.model import ModelConfig, ModelProfile


class ModelRouter:
    def __init__(
        self,
        config: ModelConfig,
        providers: dict[str, AIProvider],
        context: RunContext | None = None,
    ) -> None:
        self.config = config
        self.providers = providers
        self.context = context

    def get_profile(self, profile_id: str) -> ModelProfile:
        if profile_id not in self.config.activeProfiles:
            raise KeyError(f"Unknown model profile: {profile_id}")
        return self.config.activeProfiles[profile_id]

    def get_provider(self, profile_id: str) -> AIProvider:
        profile = self.get_profile(profile_id)
        if profile.provider not in self.providers:
            raise KeyError(f"Unknown provider: {profile.provider}")
        return self.providers[profile.provider]

    async def generate_text(
        self,
        profile_id: str,
        *,
        system_prompt: str,
        user_prompt: str,
        task: str = "generate_text",
    ) -> str:
        profile = self.get_profile(profile_id)
        provider = self.get_provider(profile_id)
        started = time.perf_counter()
        try:
            text = await provider.generate_text(
                model=profile.model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                temperature=profile.temperature,
                max_tokens=profile.maxTokens,
            )
        except Exception as exc:
            self._log_call(
                profile_id=profile_id,
                profile=profile,
                task=task,
                status="failed",
                latency_ms=self._latency_ms(started),
                input_chars=len(system_prompt) + len(user_prompt),
                error=f"{exc.__class__.__name__}: {exc}",
            )
            raise

        self._log_call(
            profile_id=profile_id,
            profile=profile,
            task=task,
            status="success",
            latency_ms=self._latency_ms(started),
            input_chars=len(system_prompt) + len(user_prompt),
            output_chars=len(text),
        )
        return text

    async def generate_json(
        self,
        profile_id: str,
        *,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        task: str = "generate_json",
    ) -> dict[str, Any]:
        profile = self.get_profile(profile_id)
        provider = self.get_provider(profile_id)
        started = time.perf_counter()
        try:
            payload = await provider.generate_json(
                model=profile.model,
                system_prompt=system_prompt,
                user_prompt=user_prompt,
                json_schema=json_schema,
                temperature=profile.temperature,
                max_tokens=profile.maxTokens,
            )
        except Exception as exc:
            self._log_call(
                profile_id=profile_id,
                profile=profile,
                task=task,
                status="failed",
                latency_ms=self._latency_ms(started),
                input_chars=len(system_prompt) + len(user_prompt),
                error=f"{exc.__class__.__name__}: {exc}",
            )
            raise

        self._log_call(
            profile_id=profile_id,
            profile=profile,
            task=task,
            status="success",
            latency_ms=self._latency_ms(started),
            input_chars=len(system_prompt) + len(user_prompt),
            output_chars=len(str(payload)),
        )
        return payload

    def _log_call(
        self,
        *,
        profile_id: str,
        profile: ModelProfile,
        task: str,
        status: str,
        latency_ms: int,
        input_chars: int,
        output_chars: int | None = None,
        error: str | None = None,
    ) -> None:
        if self.context is None:
            return

        self.context.store.append_jsonl(
            "logs/model.calls.jsonl",
            {
                "timestamp": utc_timestamp(),
                "runId": self.context.run_id,
                "stageId": self.context.stage_id,
                "profileId": profile_id,
                "provider": profile.provider,
                "model": profile.model,
                "task": task,
                "status": status,
                "latencyMs": latency_ms,
                "inputChars": input_chars,
                "outputChars": output_chars,
                "error": error,
            },
        )

    def _latency_ms(self, started: float) -> int:
        return int((time.perf_counter() - started) * 1000)
