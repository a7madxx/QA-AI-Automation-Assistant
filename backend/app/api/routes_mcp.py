from __future__ import annotations

from fastapi import APIRouter

from app.core.config_files import write_model
from app.schemas.mcp import MCPConfig, MCPStatusResponse, MCPTestResponse
from app.services.mcp_service import MCPService
from app.services.platform import services

router = APIRouter(tags=["mcp"])


@router.get("/status", response_model=MCPStatusResponse)
async def get_mcp_status() -> MCPStatusResponse:
    return MCPService(services.settings).status()


@router.get("/config", response_model=MCPConfig)
async def get_mcp_config() -> MCPConfig:
    return MCPService(services.settings).config


@router.put("/config", response_model=MCPConfig)
async def update_mcp_config(config: MCPConfig) -> MCPConfig:
    write_model(services.settings.mcp_config_path, config)
    return config


@router.post("/test", response_model=MCPTestResponse)
async def test_mcp_connection() -> MCPTestResponse:
    return await MCPService(services.settings).test_connection()
