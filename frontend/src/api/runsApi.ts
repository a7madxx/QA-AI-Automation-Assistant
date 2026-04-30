import { apiGet } from "./client";
import type { RunListResponse, RunLogsResponse } from "../types/run";

export function fetchRuns(): Promise<RunListResponse> {
  return apiGet<RunListResponse>("/api/runs");
}

export function fetchRunLogs(runId: string): Promise<RunLogsResponse> {
  return apiGet<RunLogsResponse>(`/api/runs/${runId}/logs`);
}

