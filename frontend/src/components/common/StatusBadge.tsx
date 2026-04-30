import type { StageStatus } from "../../types/stage";

const labels: Record<StageStatus, string> = {
  not_started: "Not started",
  blocked: "Blocked",
  ready: "Ready",
  running: "Running",
  needs_review: "Needs review",
  failed: "Failed",
  completed: "Completed",
  skipped: "Skipped"
};

export function StatusBadge({ status }: { status: StageStatus }) {
  return <span className={`status-badge status-${status}`}>{labels[status]}</span>;
}

