export type DiscoveryProgress = {
  runId: string;
  status: string;
  currentUrl?: string | null;
  discoveredPages: number;
  discoveredLocators: number;
  blockedActions: number;
  currentAction?: string | null;
  latestSnapshotSummary?: string | null;
  warnings: string[];
  errors: string[];
  artifacts: string[];
  metadata: Record<string, unknown>;
};
