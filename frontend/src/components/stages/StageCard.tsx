import { ChevronRight, Play } from "lucide-react";

import { StatusBadge } from "../common/StatusBadge";
import type { StageDefinition } from "../../types/stage";

export function StageCard({
  stage,
  selected,
  running,
  onSelect,
  onRun
}: {
  stage: StageDefinition;
  selected: boolean;
  running: boolean;
  onSelect: () => void;
  onRun: () => void;
}) {
  const blocked = stage.status === "blocked";
  const skipped = stage.status === "skipped";
  const canRun = stage.enabled && !running && !blocked && !skipped;
  const runTitle = blocked
    ? `Blocked by dependencies: ${stage.dependsOn.join(", ")}`
    : `Run ${stage.name}`;

  return (
    <article className={selected ? "stage-card selected" : "stage-card"}>
      <button className="stage-select" type="button" onClick={onSelect}>
        <div className="stage-card-header">
          <span className="category-label">{stage.category}</span>
          <StatusBadge status={running ? "running" : stage.status} />
        </div>
        <h2>{stage.name}</h2>
        <p>{stage.description}</p>
        <div className="stage-card-footer">
          <span>{stage.outputs.length} outputs</span>
          <ChevronRight size={16} aria-hidden="true" />
        </div>
      </button>
      <button
        className="run-button"
        type="button"
        onClick={onRun}
        disabled={!canRun}
        title={runTitle}
      >
        <Play size={15} aria-hidden="true" />
        <span>{running ? "Running" : stage.actions[0]?.label ?? "Run"}</span>
      </button>
    </article>
  );
}
