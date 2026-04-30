import { apiGet } from "./client";
import type { ModelConfig } from "../types/model";

export function fetchModelConfig(): Promise<ModelConfig> {
  return apiGet<ModelConfig>("/api/models/config");
}

