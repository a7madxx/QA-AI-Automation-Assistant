from __future__ import annotations

from pydantic import BaseModel, Field


class ModelProfile(BaseModel):
    provider: str
    model: str
    temperature: float = 0.2
    maxTokens: int | None = None
    supportsJson: bool = True
    supportsTools: bool = False
    supportsVision: bool = False
    active: bool = True


class ModelConfig(BaseModel):
    schemaVersion: str = "1.0.0"
    activeProfiles: dict[str, ModelProfile] = Field(default_factory=dict)


class ProviderTestResponse(BaseModel):
    providerId: str
    status: str
    message: str

