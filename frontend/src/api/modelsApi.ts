import { apiGet, apiPost, apiPut } from "./client";
import type { ModelConfig, ProviderTestResponse } from "../types/model";

export function fetchModelConfig(): Promise<ModelConfig> {
  return apiGet<ModelConfig>("/api/models/config");
}

export function updateModelConfig(config: ModelConfig): Promise<ModelConfig> {
  return apiPut<ModelConfig>("/api/models/config", config);
}

export function testModelProvider(providerId: string): Promise<ProviderTestResponse> {
  return apiPost<ProviderTestResponse>(`/api/models/providers/${providerId}/test`, {});
}
