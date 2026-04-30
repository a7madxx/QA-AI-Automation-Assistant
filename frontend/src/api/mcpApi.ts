import { apiGet, apiPost } from "./client";
import type { MCPStatusResponse, MCPTestResponse } from "../types/mcp";

export function fetchMCPStatus(): Promise<MCPStatusResponse> {
  return apiGet<MCPStatusResponse>("/api/mcp/status");
}

export function testMCPConnection(): Promise<MCPTestResponse> {
  return apiPost<MCPTestResponse>("/api/mcp/test", {});
}

