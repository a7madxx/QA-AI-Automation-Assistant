export type ModelProfile = {
  provider: string;
  model: string;
  temperature: number;
  maxTokens?: number | null;
  supportsJson: boolean;
  supportsTools: boolean;
  supportsVision: boolean;
  active: boolean;
};

export type ModelConfig = {
  schemaVersion: string;
  activeProfiles: Record<string, ModelProfile>;
};

export type ProviderTestResponse = {
  providerId: string;
  status: string;
  message: string;
};
