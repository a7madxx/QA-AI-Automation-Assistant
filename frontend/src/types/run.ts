import type { StageStatus } from "./stage";

export type RunSummary = {
  runId: string;
  status: StageStatus;
  entryStage: string;
  startedAt: string;
  completedAt?: string | null;
  runDir: string;
};

export type RunEvent = {
  timestamp: string;
  runId: string;
  stageId: string;
  level: string;
  message: string;
  metadata: Record<string, unknown>;
};

export type ArtifactSummary = {
  path: string;
  sizeBytes: number;
  modifiedAt: number;
};

export type RunListResponse = {
  runs: RunSummary[];
};

export type RunLogsResponse = {
  runId: string;
  events: RunEvent[];
};

export type RunDetailResponse = {
  run: Record<string, unknown>;
  artifacts: ArtifactSummary[];
};
