import { create } from "zustand";

import { fetchDiscoveryProgress } from "../api/discoveryApi";
import { fetchMCPConfig, fetchMCPStatus, testMCPConnection, updateMCPConfig } from "../api/mcpApi";
import { fetchModelConfig, testModelProvider, updateModelConfig } from "../api/modelsApi";
import { fetchRunDetail, fetchRunLogs, fetchRuns } from "../api/runsApi";
import { fetchStages, runStage as runStageRequest } from "../api/stagesApi";
import { fetchActiveSystem } from "../api/systemsApi";
import type { MCPConfig, MCPStatusResponse, MCPTestResponse } from "../types/mcp";
import type { ModelConfig, ProviderTestResponse } from "../types/model";
import type { DiscoveryProgress } from "../types/discovery";
import type { ArtifactSummary, RunEvent, RunSummary } from "../types/run";
import type { StageDefinition } from "../types/stage";
import type { TargetSystemView } from "../types/system";

export type PlatformPage = "Dashboard" | "Models" | "MCP" | "Artifacts" | "Generation" | "Runs" | "Settings";

type PlatformState = {
  currentPage: PlatformPage;
  stages: StageDefinition[];
  runs: RunSummary[];
  events: RunEvent[];
  selectedStageId?: string;
  runningStageId?: string;
  error?: string;
  activeSystem?: TargetSystemView;
  modelConfig?: ModelConfig;
  modelTestResult?: ProviderTestResponse;
  mcpConfig?: MCPConfig;
  mcpStatus?: MCPStatusResponse;
  mcpTestResult?: MCPTestResponse;
  discoveryProgress?: DiscoveryProgress;
  discoveryArtifacts: ArtifactSummary[];
  setCurrentPage: (page: PlatformPage) => void;
  setSelectedStageId: (stageId: string) => void;
  clearError: () => void;
  loadData: () => Promise<void>;
  runStage: (stageId: string) => Promise<void>;
  saveModelConfig: (config: ModelConfig) => Promise<void>;
  runModelProviderTest: (providerId: string) => Promise<void>;
  saveMCPConfig: (config: MCPConfig) => Promise<void>;
  runMCPConnectionTest: () => Promise<void>;
};

export const usePlatformStore = create<PlatformState>((set, get) => ({
  currentPage: "Dashboard",
  stages: [],
  runs: [],
  events: [],
  discoveryArtifacts: [],
  setCurrentPage: (page) => set({ currentPage: page }),
  setSelectedStageId: (stageId) => set({ selectedStageId: stageId }),
  clearError: () => set({ error: undefined }),
  loadData: async () => {
    set({ error: undefined });
    try {
      const [
        stageResponse,
        runResponse,
        systemResponse,
        modelResponse,
        mcpStatusResponse,
        mcpConfigResponse
      ] = await Promise.all([
        fetchStages(),
        fetchRuns(),
        fetchActiveSystem(),
        fetchModelConfig(),
        fetchMCPStatus(),
        fetchMCPConfig()
      ]);

      const selectedStageId = get().selectedStageId ?? stageResponse.stages[0]?.id;
      let events: RunEvent[] = [];
      const newestRun = runResponse.runs[0];
      if (newestRun) {
        events = (await fetchRunLogs(newestRun.runId)).events;
      }

      let discoveryProgress: DiscoveryProgress | undefined;
      let discoveryArtifacts: ArtifactSummary[] = [];
      const newestDiscoveryRun = runResponse.runs.find((run) => run.entryStage === "discover-app");
      if (newestDiscoveryRun) {
        const [progressResult, detailResult] = await Promise.allSettled([
          fetchDiscoveryProgress(newestDiscoveryRun.runId),
          fetchRunDetail(newestDiscoveryRun.runId)
        ]);
        discoveryProgress = progressResult.status === "fulfilled" ? progressResult.value : undefined;
        discoveryArtifacts = detailResult.status === "fulfilled" ? detailResult.value.artifacts : [];
      }

      set({
        stages: stageResponse.stages,
        runs: runResponse.runs,
        activeSystem: systemResponse.system,
        modelConfig: modelResponse,
        mcpStatus: mcpStatusResponse,
        mcpConfig: mcpConfigResponse,
        selectedStageId,
        events,
        discoveryProgress,
        discoveryArtifacts
      });
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "Could not load platform data" });
    }
  },
  runStage: async (stageId) => {
    set({ error: undefined, runningStageId: stageId });
    try {
      const response = await runStageRequest(stageId);
      const logResponse = await fetchRunLogs(response.runId);
      set({ events: logResponse.events });
      await get().loadData();
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "Stage run failed" });
    } finally {
      set({ runningStageId: undefined });
    }
  },
  saveModelConfig: async (config) => {
    set({ error: undefined });
    try {
      const modelConfig = await updateModelConfig(config);
      set({ modelConfig });
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "Model configuration save failed" });
    }
  },
  runModelProviderTest: async (providerId) => {
    set({ error: undefined });
    try {
      const modelTestResult = await testModelProvider(providerId);
      set({ modelTestResult });
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "Model provider test failed" });
    }
  },
  saveMCPConfig: async (config) => {
    set({ error: undefined });
    try {
      const mcpConfig = await updateMCPConfig(config);
      const mcpStatus = await fetchMCPStatus();
      set({ mcpConfig, mcpStatus });
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "MCP configuration save failed" });
    }
  },
  runMCPConnectionTest: async () => {
    set({ error: undefined });
    try {
      const mcpTestResult = await testMCPConnection();
      const mcpStatus = await fetchMCPStatus();
      set({ mcpTestResult, mcpStatus });
    } catch (err: unknown) {
      set({ error: err instanceof Error ? err.message : "MCP connection test failed" });
    }
  }
}));
