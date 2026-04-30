from __future__ import annotations

from pydantic import BaseModel, Field


class ConditionalDiscoveryRule(BaseModel):
    actionTextPattern: str
    allowWhenTextPattern: str
    description: str


class DiscoveryPolicyConfig(BaseModel):
    schemaVersion: str = "1.0.0"
    safeMode: bool = True
    maxDepth: int = 4
    maxActionsPerPage: int = 30
    maxVisitsPerState: int = 2
    seedPaths: list[str] = Field(default_factory=lambda: ["/"])
    allowedActionTypes: list[str] = Field(default_factory=list)
    blockedTextPatterns: list[str] = Field(default_factory=list)
    conditionalRules: list[ConditionalDiscoveryRule] = Field(default_factory=list)


class RoleConfig(BaseModel):
    roleId: str
    displayName: str
    homePath: str = "/"
    usernameEnv: str | None = None
    passwordEnv: str | None = None
    storageStatePath: str | None = None
    enabled: bool = True


class TargetSystem(BaseModel):
    id: str
    name: str
    environment: str
    baseUrl: str
    generatedTestsPath: str = "generated-tests"
    runsPath: str = "runs"
    roles: list[RoleConfig] = Field(default_factory=list)
    discoveryPolicy: DiscoveryPolicyConfig = Field(default_factory=DiscoveryPolicyConfig)


class SystemsConfig(BaseModel):
    schemaVersion: str = "1.0.0"
    activeSystemId: str
    systems: list[TargetSystem]


class SecretStatus(BaseModel):
    env: str
    configured: bool


class RoleStatus(BaseModel):
    roleId: str
    displayName: str
    homePath: str
    enabled: bool
    username: SecretStatus | None = None
    password: SecretStatus | None = None
    storageStatePath: str | None = None


class TargetSystemView(BaseModel):
    id: str
    name: str
    environment: str
    baseUrl: str
    generatedTestsPath: str
    runsPath: str
    roles: list[RoleStatus]
    discoveryPolicy: DiscoveryPolicyConfig


class SystemsResponse(BaseModel):
    activeSystemId: str
    systems: list[TargetSystemView]


class ActiveSystemResponse(BaseModel):
    system: TargetSystemView

