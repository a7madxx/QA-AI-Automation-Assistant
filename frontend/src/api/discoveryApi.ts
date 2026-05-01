import { apiGet } from "./client";
import type { DiscoveryProgress } from "../types/discovery";

export function fetchDiscoveryProgress(runId: string): Promise<DiscoveryProgress> {
  return apiGet<DiscoveryProgress>(`/api/discovery/runs/${runId}/progress`);
}
