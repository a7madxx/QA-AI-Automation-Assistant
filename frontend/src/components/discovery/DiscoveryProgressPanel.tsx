import { AlertTriangle, Ban, Compass, FileJson, Gauge, Link as LinkIcon } from "lucide-react";

import { apiUrl } from "../../api/client";
import type { DiscoveryProgress } from "../../types/discovery";
import type { ArtifactSummary, RunSummary } from "../../types/run";

function artifactHref(runId: string, path: string) {
  const encodedPath = path.split("/").map(encodeURIComponent).join("/");
  return apiUrl(`/api/artifacts/${encodeURIComponent(runId)}/${encodedPath}`);
}

function basename(path: string) {
  const parts = path.split("/");
  return parts[parts.length - 1] || path;
}

export function DiscoveryProgressPanel({
  run,
  progress,
  artifacts
}: {
  run: RunSummary | undefined;
  progress: DiscoveryProgress | undefined;
  artifacts: ArtifactSummary[];
}) {
  const discoveryArtifacts = artifacts.filter((artifact) =>
    artifact.path.startsWith("artifacts/discovery/")
  );

  return (
    <section className="discovery-panel" aria-label="Discovery progress">
      <div className="panel-title-row">
        <div>
          <span className="category-label">Discovery</span>
          <h2>Runtime discovery</h2>
        </div>
        <span className="run-id">{run?.runId ?? "No run yet"}</span>
      </div>

      <div className="discovery-metrics">
        <div>
          <Compass size={16} aria-hidden="true" />
          <span>Pages</span>
          <strong>{progress?.discoveredPages ?? 0}</strong>
        </div>
        <div>
          <LinkIcon size={16} aria-hidden="true" />
          <span>Locators</span>
          <strong>{progress?.discoveredLocators ?? 0}</strong>
        </div>
        <div>
          <Ban size={16} aria-hidden="true" />
          <span>Blocked</span>
          <strong>{progress?.blockedActions ?? 0}</strong>
        </div>
        <div>
          <Gauge size={16} aria-hidden="true" />
          <span>Status</span>
          <strong>{progress?.status ?? run?.status ?? "idle"}</strong>
        </div>
      </div>

      <div className="discovery-current">
        <span>{progress?.currentAction ?? "Waiting for discovery output"}</span>
        <strong>{progress?.currentUrl ?? "No URL captured"}</strong>
        {progress?.latestSnapshotSummary ? <p>{progress.latestSnapshotSummary}</p> : null}
      </div>

      {progress?.errors.length ? (
        <div className="discovery-alert error-text">
          <AlertTriangle size={16} aria-hidden="true" />
          <span>{progress.errors[0]}</span>
        </div>
      ) : null}

      {progress?.warnings.length ? (
        <div className="discovery-alert warn-text">
          <AlertTriangle size={16} aria-hidden="true" />
          <span>{progress.warnings[0]}</span>
        </div>
      ) : null}

      <div className="artifact-links">
        <div className="artifact-links-header">
          <FileJson size={16} aria-hidden="true" />
          <span>Artifacts</span>
        </div>
        {run && discoveryArtifacts.length ? (
          <div className="pill-list">
            {discoveryArtifacts.slice(0, 8).map((artifact) => (
              <a
                key={artifact.path}
                className="pill link-pill"
                href={artifactHref(run.runId, artifact.path)}
                target="_blank"
                rel="noreferrer"
              >
                {basename(artifact.path)}
              </a>
            ))}
          </div>
        ) : (
          <p className="muted small">No discovery artifacts yet</p>
        )}
      </div>
    </section>
  );
}
