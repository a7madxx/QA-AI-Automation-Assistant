import { useCallback, useEffect, useMemo, useState } from "react";

import { fetchMCPStatus } from "../api/mcpApi";
import { fetchModelConfig } from "../api/modelsApi";
import { fetchRunLogs, fetchRuns } from "../api/runsApi";
import { fetchStages, runStage } from "../api/stagesApi";
import { fetchActiveSystem } from "../api/systemsApi";
import { ErrorPanel } from "../components/common/ErrorPanel";
import { TopBar } from "../components/layout/TopBar";
import { LogViewer } from "../components/logs/LogViewer";
import { StageCard } from "../components/stages/StageCard";
import { StageDetailPanel } from "../components/stages/StageDetailPanel";
import { SystemOverview } from "../components/system/SystemOverview";
import type { MCPStatusResponse } from "../types/mcp";
import type { ModelConfig } from "../types/model";
import type { RunEvent, RunSummary } from "../types/run";
import type { StageDefinition } from "../types/stage";
import type { TargetSystemView } from "../types/system";

export function DashboardPage() {
  const [stages, setStages] = useState<StageDefinition[]>([]);
  const [runs, setRuns] = useState<RunSummary[]>([]);
  const [events, setEvents] = useState<RunEvent[]>([]);
  const [selectedStageId, setSelectedStageId] = useState<string | undefined>();
  const [runningStageId, setRunningStageId] = useState<string | undefined>();
  const [error, setError] = useState<string | undefined>();
  const [activeSystem, setActiveSystem] = useState<TargetSystemView | undefined>();
  const [modelConfig, setModelConfig] = useState<ModelConfig | undefined>();
  const [mcpStatus, setMCPStatus] = useState<MCPStatusResponse | undefined>();

  const selectedStage = useMemo(
    () => stages.find((stage) => stage.id === selectedStageId) ?? stages[0],
    [selectedStageId, stages]
  );
  const latestRun = runs[0];

  const loadData = useCallback(async () => {
    setError(undefined);
    const [stageResponse, runResponse, systemResponse, modelResponse, mcpResponse] = await Promise.all([
      fetchStages(),
      fetchRuns(),
      fetchActiveSystem(),
      fetchModelConfig(),
      fetchMCPStatus()
    ]);
    setStages(stageResponse.stages);
    setRuns(runResponse.runs);
    setActiveSystem(systemResponse.system);
    setModelConfig(modelResponse);
    setMCPStatus(mcpResponse);
    if (!selectedStageId && stageResponse.stages[0]) {
      setSelectedStageId(stageResponse.stages[0].id);
    }

    const newestRun = runResponse.runs[0];
    if (newestRun) {
      const logResponse = await fetchRunLogs(newestRun.runId);
      setEvents(logResponse.events);
    } else {
      setEvents([]);
    }
  }, [selectedStageId]);

  useEffect(() => {
    loadData().catch((err: unknown) => {
      setError(err instanceof Error ? err.message : "Could not load dashboard data");
    });
  }, [loadData]);

  const handleRun = async (stageId: string) => {
    setError(undefined);
    setRunningStageId(stageId);
    try {
      const response = await runStage(stageId);
      const logResponse = await fetchRunLogs(response.runId);
      setEvents(logResponse.events);
      await loadData();
    } catch (err: unknown) {
      setError(err instanceof Error ? err.message : "Stage run failed");
    } finally {
      setRunningStageId(undefined);
    }
  };

  const completedCount = stages.filter((stage) => stage.status === "completed").length;
  const readyCount = stages.filter((stage) => stage.status === "ready").length;
  const blockedCount = stages.filter((stage) => stage.status === "blocked").length;

  return (
    <>
      <TopBar
        onRefresh={() => {
          loadData().catch((err: unknown) => {
            setError(err instanceof Error ? err.message : "Refresh failed");
          });
        }}
      />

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

      <div className="dashboard-grid">
        <section className="stage-list" aria-label="Stages">
          {stages.map((stage) => (
            <StageCard
              key={stage.id}
              stage={stage}
              selected={stage.id === selectedStage?.id}
              running={runningStageId === stage.id}
              onSelect={() => setSelectedStageId(stage.id)}
              onRun={() => handleRun(stage.id)}
            />
          ))}
        </section>

        <div className="right-rail">
          <StageDetailPanel
            stage={selectedStage}
            running={runningStageId === selectedStage?.id}
            onRun={() => selectedStage && handleRun(selectedStage.id)}
          />
          <LogViewer latestRun={latestRun} events={events} />
        </div>
      </div>
    </>
  );
}
