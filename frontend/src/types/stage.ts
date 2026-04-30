export type StageStatus =
  | "not_started"
  | "blocked"
  | "ready"
  | "running"
  | "needs_review"
  | "failed"
  | "completed"
  | "skipped";

export type StageAction = {
  id: string;
  label: string;
  dangerous: boolean;
};

export type StageDefinition = {
  id: string;
  name: string;
  description: string;
  category: string;
  enabled: boolean;
  status: StageStatus;
  dependsOn: string[];
  inputs: string[];
  outputs: string[];
  actions: StageAction[];
  latestRunId?: string | null;
};

export type StageListResponse = {
  stages: StageDefinition[];
};

export type StageRunResponse = {
  runId: string;
  stageId: string;
  status: StageStatus;
  artifacts: string[];
  warnings: string[];
  errors: string[];
  runDir: string;
};

