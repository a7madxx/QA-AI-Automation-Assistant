import { useEffect, useMemo } from "react";

import { ErrorPanel } from "../components/common/ErrorPanel";
import { DiscoveryProgressPanel } from "../components/discovery/DiscoveryProgressPanel";
import { TopBar } from "../components/layout/TopBar";
import { LogViewer } from "../components/logs/LogViewer";
import { StageCard } from "../components/stages/StageCard";
import { StageDetailPanel } from "../components/stages/StageDetailPanel";
import { SystemOverview } from "../components/system/SystemOverview";
import { usePlatformStore } from "../state/platformStore";

export function DashboardPage() {
  const stages = usePlatformStore((state) => state.stages);
  const runs = usePlatformStore((state) => state.runs);
  const events = usePlatformStore((state) => state.events);
  const selectedStageId = usePlatformStore((state) => state.selectedStageId);
  const runningStageId = usePlatformStore((state) => state.runningStageId);
  const error = usePlatformStore((state) => state.error);
  const activeSystem = usePlatformStore((state) => state.activeSystem);
  const modelConfig = usePlatformStore((state) => state.modelConfig);
  const mcpStatus = usePlatformStore((state) => state.mcpStatus);
  const discoveryProgress = usePlatformStore((state) => state.discoveryProgress);
  const discoveryArtifacts = usePlatformStore((state) => state.discoveryArtifacts);
  const loadData = usePlatformStore((state) => state.loadData);
  const runStage = usePlatformStore((state) => state.runStage);
  const setSelectedStageId = usePlatformStore((state) => state.setSelectedStageId);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const selectedStage = useMemo(
    () => stages.find((stage) => stage.id === selectedStageId) ?? stages[0],
    [selectedStageId, stages]
  );
  const latestRun = runs[0];
  const latestDiscoveryRun = useMemo(
    () => runs.find((run) => run.entryStage === "discover-app"),
    [runs]
  );

  const completedCount = stages.filter((stage) => stage.status === "completed").length;
  const readyCount = stages.filter((stage) => stage.status === "ready").length;
  const blockedCount = stages.filter((stage) => stage.status === "blocked").length;

  return (
    <>
      <TopBar onRefresh={() => void loadData()} />

      {error ? <ErrorPanel message={error} /> : null}

      <SystemOverview system={activeSystem} modelConfig={modelConfig} mcpStatus={mcpStatus} />

      <section className="summary-strip" aria-label="Run summary">
        <div>
          <span>{stages.length}</span>
          <p>Registered stages</p>
        </div>
        <div>
          <span>{completedCount}</span>
          <p>Completed</p>
        </div>
        <div>
          <span>{readyCount}</span>
          <p>Ready</p>
        </div>
        <div>
          <span>{blockedCount}</span>
          <p>Blocked</p>
        </div>
      </section>

      <DiscoveryProgressPanel
        run={latestDiscoveryRun}
        progress={discoveryProgress}
        artifacts={discoveryArtifacts}
      />

      <div className="dashboard-grid">
        <section className="stage-list" aria-label="Stages">
          {stages.map((stage) => (
            <StageCard
              key={stage.id}
              stage={stage}
              selected={stage.id === selectedStage?.id}
              running={runningStageId === stage.id}
              onSelect={() => setSelectedStageId(stage.id)}
              onRun={() => void runStage(stage.id)}
            />
          ))}
        </section>

        <div className="right-rail">
          <StageDetailPanel
            stage={selectedStage}
            running={runningStageId === selectedStage?.id}
            onRun={() => selectedStage && void runStage(selectedStage.id)}
          />
          <LogViewer latestRun={latestRun} events={events} />
        </div>
      </div>
    </>
  );
}
