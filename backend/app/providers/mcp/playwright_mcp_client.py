from __future__ import annotations

import asyncio
import os
import shutil
import time
from pathlib import Path
from typing import Awaitable, Callable, TypeVar

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from app.providers.mcp.base import MCPClient
from app.schemas.mcp import MCPClientConfig, MCPTestResponse

SessionResultT = TypeVar("SessionResultT")


class PlaywrightMCPClient(MCPClient):
    def __init__(self, config: MCPClientConfig, project_root: Path) -> None:
        self.config = config
        self.project_root = project_root

    async def health_check(self) -> MCPTestResponse:
        started = time.perf_counter()
        resolved_command = shutil.which(self.config.command) or self.config.command
        cwd = (self.project_root / self.config.cwd).resolve()

        try:
            async with asyncio.timeout(self.config.timeoutMs / 1000):
                params = StdioServerParameters(
                    command=resolved_command,
                    args=self.config.args,
                    cwd=str(cwd),
                    env=self.sanitized_env(),
                )
                async with stdio_client(params) as (read, write):
                    async with ClientSession(read, write) as session:
                        await session.initialize()
                        tools_response = await session.list_tools()

            latency_ms = int((time.perf_counter() - started) * 1000)
            tools = [tool.name for tool in tools_response.tools]
            return MCPTestResponse(
                configured=True,
                connected=True,
                status="ok",
                activeClientId=self.config.id,
                displayName=self.config.displayName,
                toolCount=len(tools),
                tools=tools[:30],
                latencyMs=latency_ms,
                message="Playwright MCP initialized and returned its tool list.",
            )
        except TimeoutError as exc:
            return self._failure(started, "timeout", "Playwright MCP health check timed out.", exc)
        except Exception as exc:
            return self._failure(
                started,
                "failed",
                "Playwright MCP health check failed before tool listing completed.",
                exc,
            )

    def _failure(
        self,
        started: float,
        status: str,
        message: str,
        exc: Exception,
    ) -> MCPTestResponse:
        latency_ms = int((time.perf_counter() - started) * 1000)
        return MCPTestResponse(
            configured=True,
            connected=False,
            status=status,
            activeClientId=self.config.id,
            displayName=self.config.displayName,
            latencyMs=latency_ms,
            message=message,
            error=f"{exc.__class__.__name__}: {exc}",
        )

    async def run_with_session(
        self,
        callback: Callable[[ClientSession], Awaitable[SessionResultT]],
    ) -> SessionResultT:
        """Run a callback within a Playwright MCP session.

        Uses discoveryTimeoutMs (default 10 min) instead of the health-check
        timeoutMs (default 45 s), because discovery sessions can take minutes.
        """
        resolved_command = shutil.which(self.config.command) or self.config.command
        cwd = (self.project_root / self.config.cwd).resolve()
        params = StdioServerParameters(
            command=resolved_command,
            args=self.config.args,
            cwd=str(cwd),
            env=self.sanitized_env(),
        )
        async with asyncio.timeout(self.config.discoveryTimeoutMs / 1000):
            async with stdio_client(params) as (read, write):
                async with ClientSession(read, write) as session:
                    await session.initialize()
                    return await callback(session)

    def sanitized_env(self) -> dict[str, str]:
        allowed_keys = [
            "PATH",
            "PATHEXT",
            "SYSTEMROOT",
            "COMSPEC",
            "USERPROFILE",
            "APPDATA",
            "LOCALAPPDATA",
            "TEMP",
            "TMP",
            "HOME",
            "PROGRAMFILES",
            "PROGRAMFILES(X86)",
            "NODE_ENV",
            "NODE_OPTIONS",
            "NODE_PATH",
        ]
        allowed_prefixes = ("NPM_", "PLAYWRIGHT_")
        env = {key: value for key in allowed_keys if (value := os.environ.get(key))}
        env.update(
            {
                key: value
                for key, value in os.environ.items()
                if key.upper().startswith(allowed_prefixes)
            }
        )
        env["PLAYWRIGHT_MCP_HEADLESS"] = "0"
        return env
