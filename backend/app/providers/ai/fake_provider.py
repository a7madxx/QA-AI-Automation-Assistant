from __future__ import annotations

from typing import Any

from app.providers.ai.base import AIProvider


class FakeProvider(AIProvider):
    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        return {
            "provider": "fake",
            "model": model,
            "structured": True,
            "message": "Fake JSON response for local pipeline testing.",
            "schemaKeys": sorted(json_schema.keys()),
        }

    async def generate_text(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        return f"Fake response from {model}: {user_prompt[:120]}"

