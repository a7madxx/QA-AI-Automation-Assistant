import { apiGet, apiPost, apiPut } from "./client";
import type { MCPConfig, MCPStatusResponse, MCPTestResponse } from "../types/mcp";

export function fetchMCPStatus(): Promise<MCPStatusResponse> {
  return apiGet<MCPStatusResponse>("/api/mcp/status");
}

export function fetchMCPConfig(): Promise<MCPConfig> {
  return apiGet<MCPConfig>("/api/mcp/config");
}

export function updateMCPConfig(config: MCPConfig): Promise<MCPConfig> {
  return apiPut<MCPConfig>("/api/mcp/config", config);
}

export function testMCPConnection(): Promise<MCPTestResponse> {
  return apiPost<MCPTestResponse>("/api/mcp/test", {});
}
