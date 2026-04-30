from __future__ import annotations

from app.providers.ai.base import AIProvider
from app.schemas.model import ModelConfig, ModelProfile


class ModelRouter:
    def __init__(self, config: ModelConfig, providers: dict[str, AIProvider]) -> None:
        self.config = config
        self.providers = providers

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
    ) -> str:
        profile = self.get_profile(profile_id)
        provider = self.get_provider(profile_id)
        return await provider.generate_text(
            model=profile.model,
            system_prompt=system_prompt,
            user_prompt=user_prompt,
            temperature=profile.temperature,
            max_tokens=profile.maxTokens,
        )

