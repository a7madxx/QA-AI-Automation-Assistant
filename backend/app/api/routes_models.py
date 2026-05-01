from __future__ import annotations

import os

from fastapi import APIRouter
import httpx

from app.core.config_files import write_model
from app.schemas.model import ModelConfig, ProviderTestResponse
from app.providers.ai.gemini_provider import GeminiProvider
from app.services.platform import services

router = APIRouter(tags=["models"])


@router.get("/config", response_model=ModelConfig)
async def get_model_config() -> ModelConfig:
    return services.model_config


@router.put("/config", response_model=ModelConfig)
async def update_model_config(config: ModelConfig) -> ModelConfig:
    write_model(services.settings.model_profiles_config_path, config)
    services.model_config = config
    return config


@router.post("/providers/{provider_id}/test", response_model=ProviderTestResponse)
async def test_provider(provider_id: str) -> ProviderTestResponse:
    if provider_id == "fake":
        return ProviderTestResponse(
            providerId=provider_id,
            status="ok",
            message="Fake provider is available for local scaffold testing.",
        )

    if provider_id == "gemini":
        if not os.getenv("GEMINI_API_KEY"):
            return ProviderTestResponse(
                providerId=provider_id,
                status="missing_api_key",
                message="GEMINI_API_KEY is not configured in the local environment.",
            )
        try:
            result = await GeminiProvider().test_connection()
        except httpx.HTTPError as exc:
            return ProviderTestResponse(
                providerId=provider_id,
                status="failed",
                message=f"Gemini API connection failed: {exc.__class__.__name__}",
            )
        except RuntimeError as exc:
            return ProviderTestResponse(
                providerId=provider_id,
                status="failed",
                message=str(exc),
            )
        return ProviderTestResponse(
            providerId=provider_id,
            status=result["status"],
            message="Gemini API key is configured and the models endpoint responded.",
        )

    return ProviderTestResponse(
        providerId=provider_id,
        status="not_implemented",
        message="Provider adapter is planned for a later version.",
    )
