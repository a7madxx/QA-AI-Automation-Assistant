from __future__ import annotations

from app.core.ids import utc_timestamp
from app.core.config import AppSettings
from app.core.run_context import RunContext
from app.schemas.run import WorkerResult
from app.schemas.stage import StageStatus
from app.services.mcp_service import MCPService
from app.workers.base import BaseWorker


class ConnectPlaywrightMCPWorker(BaseWorker):
    stage_id = "connect-playwright-mcp"

    def __init__(self, settings: AppSettings) -> None:
        self.settings = settings

    async def run(self, context: RunContext) -> WorkerResult:
        context.log.event("info", "Starting Playwright MCP connection test")
        result = await MCPService(self.settings).test_connection()
        return await self._write_result(context, result)

    async def _write_result(self, context: RunContext, result) -> WorkerResult:
        artifact_path = "artifacts/integration/mcp.connection.status.json"
        context.store.write_json(
            artifact_path,
            {
                "schemaVersion": "1.0.0",
                "artifactType": "mcp-connection-status",
                "runId": context.run_id,
                "generatedAt": utc_timestamp(),
                "producer": self.stage_id,
                "source": ["config/mcp.json"],
                "data": result.model_dump(),
            },
        )
        context.log.event(
            "info" if result.connected else "error",
            result.message,
            {
                "status": result.status,
                "connected": result.connected,
                "toolCount": result.toolCount,
            },
        )
        return WorkerResult(
            status=StageStatus.completed if result.connected else StageStatus.failed,
            artifacts=[artifact_path],
            errors=[] if result.connected else [result.message],
        )
