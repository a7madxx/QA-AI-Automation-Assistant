from __future__ import annotations

from pydantic import BaseModel, Field


class MCPClientConfig(BaseModel):
    id: str
    displayName: str
    transport: str = "stdio"
    command: str
    args: list[str] = Field(default_factory=list)
    cwd: str = "."
    timeoutMs: int = 45000
    discoveryTimeoutMs: int = 600000  # 10 minutes for long-running discovery
    enabled: bool = True


class MCPConfig(BaseModel):
    schemaVersion: str = "1.0.0"
    activeClientId: str
    clients: list[MCPClientConfig] = Field(default_factory=list)


class MCPStatusResponse(BaseModel):
    configured: bool
    connected: bool
    status: str
    activeClientId: str | None = None
    displayName: str | None = None
    command: str | None = None
    resolvedCommand: str | None = None
    args: list[str] = Field(default_factory=list)
    message: str


class MCPTestResponse(BaseModel):
    configured: bool
    connected: bool
    status: str
    activeClientId: str | None = None
    displayName: str | None = None
    toolCount: int = 0
    tools: list[str] = Field(default_factory=list)
    latencyMs: int | None = None
    message: str
    error: str | None = None

