import { Save, TestTube2 } from "lucide-react";
import { useEffect, useMemo, useState } from "react";

import { ErrorPanel } from "../components/common/ErrorPanel";
import { TopBar } from "../components/layout/TopBar";
import { usePlatformStore } from "../state/platformStore";
import type { ModelConfig } from "../types/model";

export function ModelsPage() {
  const modelConfig = usePlatformStore((state) => state.modelConfig);
  const modelTestResult = usePlatformStore((state) => state.modelTestResult);
  const error = usePlatformStore((state) => state.error);
  const loadData = usePlatformStore((state) => state.loadData);
  const saveModelConfig = usePlatformStore((state) => state.saveModelConfig);
  const runModelProviderTest = usePlatformStore((state) => state.runModelProviderTest);
  const [draft, setDraft] = useState("");
  const [draftError, setDraftError] = useState<string | undefined>();

  useEffect(() => {
    void loadData();
  }, [loadData]);

  useEffect(() => {
    if (modelConfig) {
      setDraft(JSON.stringify(modelConfig, null, 2));
    }
  }, [modelConfig]);

  const profiles = useMemo(
    () => Object.entries(modelConfig?.activeProfiles ?? {}),
    [modelConfig]
  );

  const handleSave = async () => {
    setDraftError(undefined);
    try {
      await saveModelConfig(JSON.parse(draft) as ModelConfig);
    } catch (err: unknown) {
      setDraftError(err instanceof Error ? err.message : "Invalid model JSON");
    }
  };

  return (
    <>
      <TopBar
        title="Model Providers"
        subtitle="Profiles, providers, and local smoke validation"
        onRefresh={() => void loadData()}
      />

      {error ? <ErrorPanel message={error} /> : null}
      {draftError ? <ErrorPanel message={draftError} /> : null}

      <div className="settings-grid">
        <section className="settings-panel">
          <div className="panel-title-row">
            <h2>Profiles</h2>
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
            aria-label="Model configuration JSON"
          />
        </section>

        <section className="settings-panel">
          <h2>Provider Status</h2>
          <div className="provider-list">
            {profiles.map(([profileId, profile]) => (
              <article className="provider-row" key={profileId}>
                <div>
                  <strong>{profileId}</strong>
                  <span>{profile.provider} / {profile.model}</span>
                </div>
                <button
                  className="icon-button text-button"
                  type="button"
                  onClick={() => void runModelProviderTest(profile.provider)}
                >
                  <TestTube2 size={16} aria-hidden="true" />
                  <span>Test</span>
                </button>
              </article>
            ))}
          </div>

          {modelTestResult ? (
            <div className="result-box">
              <strong>{modelTestResult.providerId}: {modelTestResult.status}</strong>
              <p>{modelTestResult.message}</p>
            </div>
          ) : null}
        </section>
      </div>
    </>
  );
}
