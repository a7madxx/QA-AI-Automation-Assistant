from __future__ import annotations

from abc import ABC, abstractmethod

from app.schemas.mcp import MCPTestResponse


class MCPClient(ABC):
    @abstractmethod
    async def health_check(self) -> MCPTestResponse:
        pass

