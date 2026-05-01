from __future__ import annotations

import json
import os
import re
from typing import Any

import httpx

from app.providers.ai.base import AIProvider


class GeminiProvider(AIProvider):
    def __init__(
        self,
        api_key_env: str = "GEMINI_API_KEY",
        base_url: str = "https://generativelanguage.googleapis.com/v1beta",
    ) -> None:
        self.api_key_env = api_key_env
        self.base_url = base_url.rstrip("/")

    @property
    def is_configured(self) -> bool:
        return bool(os.getenv(self.api_key_env))

    async def test_connection(self) -> dict[str, Any]:
        api_key = self._api_key()
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.get(
                f"{self.base_url}/models",
                headers={"x-goog-api-key": api_key},
                params={"pageSize": 1},
            )
            response.raise_for_status()
            payload = response.json()
        return {
            "status": "ok",
            "modelCountVisible": len(payload.get("models", [])),
        }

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
        schema_prompt = (
            "Return only JSON matching this schema. Do not include Markdown.\n"
            f"Schema: {json_schema}"
        )
        response_text = await self.generate_text(
            model=model,
            system_prompt=system_prompt,
            user_prompt=f"{user_prompt}\n\n{schema_prompt}",
            temperature=temperature,
            max_tokens=max_tokens,
        )
        try:
            return json.loads(_strip_markdown_json(response_text))
        except Exception:
            return {"rawText": response_text}

    async def generate_text(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        api_key = self._api_key()
        body: dict[str, Any] = {
            "systemInstruction": {
                "parts": [{"text": system_prompt}],
            },
            "contents": [
                {
                    "role": "user",
                    "parts": [{"text": user_prompt}],
                }
            ],
            "generationConfig": {
                "temperature": temperature,
            },
        }
        if max_tokens is not None:
            body["generationConfig"]["maxOutputTokens"] = max_tokens

        async with httpx.AsyncClient(timeout=60) as client:
            response = await client.post(
                f"{self.base_url}/models/{model}:generateContent",
                headers={
                    "x-goog-api-key": api_key,
                    "Content-Type": "application/json",
                },
                json=body,
            )
            response.raise_for_status()
            payload = response.json()

        candidates = payload.get("candidates", [])
        if not candidates:
            return ""
        parts = candidates[0].get("content", {}).get("parts", [])
        return "".join(part.get("text", "") for part in parts)

    def _api_key(self) -> str:
        api_key = os.getenv(self.api_key_env)
        if not api_key:
            raise RuntimeError(f"{self.api_key_env} is not configured")
        return api_key


def _strip_markdown_json(response_text: str) -> str:
    stripped = response_text.strip()
    fenced = re.search(r"```(?:json)?\s*(?P<body>.*?)\s*```", stripped, re.DOTALL | re.IGNORECASE)
    if fenced:
        return fenced.group("body").strip()
    return stripped
