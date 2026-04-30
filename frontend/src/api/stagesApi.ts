import { apiGet, apiPost } from "./client";
import type { StageListResponse, StageRunResponse } from "../types/stage";

export function fetchStages(): Promise<StageListResponse> {
  return apiGet<StageListResponse>("/api/stages");
}

export function runStage(stageId: string): Promise<StageRunResponse> {
  return apiPost<StageRunResponse>(`/api/stages/${stageId}/run`, {
    projectId: "local-user",
    options: {}
  });
}

