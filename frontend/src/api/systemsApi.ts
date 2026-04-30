import { apiGet } from "./client";
import type { ActiveSystemResponse } from "../types/system";

export function fetchActiveSystem(): Promise<ActiveSystemResponse> {
  return apiGet<ActiveSystemResponse>("/api/systems/active");
}

