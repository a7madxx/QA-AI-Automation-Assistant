import { Save, TestTube2 } from "lucide-react";
import { useEffect, useState } from "react";

import { ErrorPanel } from "../components/common/ErrorPanel";
import { TopBar } from "../components/layout/TopBar";
import { usePlatformStore } from "../state/platformStore";
import type { MCPConfig } from "../types/mcp";

export function MCPPage() {
  const mcpConfig = usePlatformStore((state) => state.mcpConfig);
  const mcpStatus = usePlatformStore((state) => state.mcpStatus);
  const mcpTestResult = usePlatformStore((state) => state.mcpTestResult);
  const error = usePlatformStore((state) => state.error);
  const loadData = usePlatformStore((state) => state.loadData);
  const saveMCPConfig = usePlatformStore((state) => state.saveMCPConfig);
  const runMCPConnectionTest = usePlatformStore((state) => state.runMCPConnectionTest);
  const [draft, setDraft] = useState("");
  const [draftError, setDraftError] = useState<string | undefined>();

  useEffect(() => {
    void loadData();
  }, [loadData]);

  useEffect(() => {
    if (mcpConfig) {
      setDraft(JSON.stringify(mcpConfig, null, 2));
    }
  }, [mcpConfig]);

  const handleSave = async () => {
    setDraftError(undefined);
    try {
      await saveMCPConfig(JSON.parse(draft) as MCPConfig);
    } catch (err: unknown) {
      setDraftError(err instanceof Error ? err.message : "Invalid MCP JSON");
    }
  };

  return (
    <>
      <TopBar
        title="MCP Connection"
        subtitle="Headed Playwright MCP configuration and health checks"
        onRefresh={() => void loadData()}
      />

      {error ? <ErrorPanel message={error} /> : null}
      {draftError ? <ErrorPanel message={draftError} /> : null}

      <div className="settings-grid">
        <section className="settings-panel">
          <div className="panel-title-row">
            <h2>Client Config</h2>
            <button className="primary-action" type="button" onClick={() => void handleSave()}>
              <Save size={16} aria-hidden="true" />
              <span>Save</span>
            </button>
          </div>

          <textarea
            className="config-editor"
            value={draft}
            onChange={(event) => setDraft(event.target.value)}
            spellCheck={false}
            aria-label="MCP configuration JSON"
          />
        </section>

        <section className="settings-panel">
          <div className="panel-title-row">
            <h2>Status</h2>
            <button className="icon-button text-button" type="button" onClick={() => void runMCPConnectionTest()}>
              <TestTube2 size={16} aria-hidden="true" />
              <span>Test</span>
            </button>
          </div>

          <div className="result-box">
            <strong>{mcpStatus?.status ?? "Unknown"}</strong>
            <p>{mcpStatus?.message ?? "No status loaded"}</p>
          </div>

          {mcpTestResult ? (
            <div className="result-box">
              <strong>{mcpTestResult.status}</strong>
              <p>{mcpTestResult.message}</p>
              <span>{mcpTestResult.toolCount} tools</span>
            </div>
          ) : null}
        </section>
      </div>
    </>
  );
}
