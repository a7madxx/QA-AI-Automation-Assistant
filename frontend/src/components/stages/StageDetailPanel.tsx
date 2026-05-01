import { FileJson, GitBranch, ListChecks, Play } from "lucide-react";

import { StatusBadge } from "../common/StatusBadge";
import type { StageDefinition } from "../../types/stage";

function PillList({ items, empty }: { items: string[]; empty: string }) {
  if (items.length === 0) {
    return <p className="muted small">{empty}</p>;
  }

  return (
    <div className="pill-list">
      {items.map((item) => (
        <span key={item} className="pill">
          {item}
        </span>
      ))}
    </div>
  );
}

export function StageDetailPanel({
  stage,
  running,
  onRun
}: {
  stage: StageDefinition | undefined;
  running: boolean;
  onRun: () => void;
}) {
  if (!stage) {
    return <section className="detail-panel empty-panel">Select a stage</section>;
  }

  const blocked = stage.status === "blocked";
  const skipped = stage.status === "skipped";
  const canRun = stage.enabled && !running && !blocked && !skipped;
  const runTitle = blocked
    ? `Blocked by dependencies: ${stage.dependsOn.join(", ")}`
    : `Run ${stage.name}`;

  return (
    <section className="detail-panel">
      <div className="detail-header">
        <div>
          <span className="category-label">{stage.category}</span>
          <h2>{stage.name}</h2>
        </div>
        <StatusBadge status={running ? "running" : stage.status} />
      </div>

      <p className="detail-description">{stage.description}</p>

      <button
        className="primary-action"
        type="button"
        onClick={onRun}
        disabled={!canRun}
        title={runTitle}
      >
        <Play size={16} aria-hidden="true" />
        <span>{running ? "Running" : stage.actions[0]?.label ?? "Run Stage"}</span>
      </button>

      <div className="detail-section">
        <h3>
          <GitBranch size={16} aria-hidden="true" />
          Dependencies
        </h3>
        <PillList items={stage.dependsOn} empty="No dependencies" />
      </div>

      <div className="detail-section">
        <h3>
          <ListChecks size={16} aria-hidden="true" />
          Inputs
        </h3>
        <PillList items={stage.inputs} empty="No required inputs" />
      </div>

      <div className="detail-section">
        <h3>
          <FileJson size={16} aria-hidden="true" />
          Outputs
        </h3>
        <PillList items={stage.outputs} empty="No declared outputs" />
      </div>
    </section>
  );
}
