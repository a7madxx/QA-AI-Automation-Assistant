from __future__ import annotations

import shutil

from app.core.config import AppSettings
from app.core.config_files import read_model
from app.providers.mcp.playwright_mcp_client import PlaywrightMCPClient
from app.schemas.mcp import MCPClientConfig, MCPConfig, MCPStatusResponse, MCPTestResponse


class MCPService:
    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings
        self.config = self._load_config()

    def status(self) -> MCPStatusResponse:
        client = self.active_client()
        if client is None:
            return MCPStatusResponse(
                configured=False,
                connected=False,
                status="not_configured",
                message="No enabled MCP client is configured.",
            )

        resolved = shutil.which(client.command)
        return MCPStatusResponse(
            configured=True,
            connected=False,
            status="configured" if resolved else "command_not_found",
            activeClientId=client.id,
            displayName=client.displayName,
            command=client.command,
            resolvedCommand=resolved,
            args=client.args,
            message=(
                "MCP client is configured. Run a connection test to initialize the server."
                if resolved
                else f"Command is not available on PATH: {client.command}"
            ),
        )

    async def test_connection(self) -> MCPTestResponse:
        client = self.active_client()
        if client is None:
            return MCPTestResponse(
                configured=False,
                connected=False,
                status="not_configured",
                message="No enabled MCP client is configured.",
            )

        if client.transport != "stdio":
            return MCPTestResponse(
                configured=True,
                connected=False,
                status="unsupported_transport",
                activeClientId=client.id,
                displayName=client.displayName,
                message=f"Unsupported MCP transport: {client.transport}",
            )

        return await PlaywrightMCPClient(client, self.settings.project_root).health_check()

    def active_client(self) -> MCPClientConfig | None:
        for client in self.config.clients:
            if client.id == self.config.activeClientId and client.enabled:
                return client
        return None

    def _load_config(self) -> MCPConfig:
        fallback = {
            "schemaVersion": "1.0.0",
            "activeClientId": "playwright",
            "clients": [],
        }
        return read_model(self.settings.mcp_config_path, MCPConfig, fallback)

