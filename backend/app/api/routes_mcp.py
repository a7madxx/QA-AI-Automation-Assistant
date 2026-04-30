from __future__ import annotations

from fastapi import APIRouter

from app.schemas.mcp import MCPStatusResponse, MCPTestResponse
from app.services.mcp_service import MCPService
from app.services.platform import services

router = APIRouter(tags=["mcp"])


@router.get("/status", response_model=MCPStatusResponse)
async def get_mcp_status() -> MCPStatusResponse:
    return MCPService(services.settings).status()


@router.post("/test", response_model=MCPTestResponse)
async def test_mcp_connection() -> MCPTestResponse:
    return await MCPService(services.settings).test_connection()
