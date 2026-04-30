import { KeyRound, MonitorCheck, MonitorX, ShieldCheck, ShieldQuestion } from "lucide-react";

import type { MCPStatusResponse } from "../../types/mcp";
import type { ModelConfig } from "../../types/model";
import type { TargetSystemView } from "../../types/system";

function envStatus(configured: boolean) {
  return configured ? "Configured" : "Missing";
}

export function SystemOverview({
  system,
  modelConfig,
  mcpStatus
}: {
  system: TargetSystemView | undefined;
  modelConfig: ModelConfig | undefined;
  mcpStatus: MCPStatusResponse | undefined;
}) {
  const discoveryProfile = modelConfig?.activeProfiles.discovery_reasoning;
  const role = system?.roles[0];
  const credentialsReady = Boolean(role?.username?.configured && role?.password?.configured);

  return (
    <section className="system-overview" aria-label="Active system">
      <div className="system-main">
        <span className="category-label">Active system</span>
        <h2>{system?.name ?? "No system configured"}</h2>
        <p>{system ? `${system.environment} · ${system.baseUrl}` : "Add a target system first"}</p>
      </div>

      <div className="system-facts">
        <div>
          <span>Role</span>
          <strong>{role?.displayName ?? "None"}</strong>
        </div>
        <div>
          <span>Credentials</span>
          <strong className={credentialsReady ? "ok-text" : "warn-text"}>
            {credentialsReady ? <ShieldCheck size={15} aria-hidden="true" /> : <ShieldQuestion size={15} aria-hidden="true" />}
            {role ? envStatus(credentialsReady) : "Missing"}
          </strong>
        </div>
        <div>
          <span>Model profile</span>
          <strong>
            <KeyRound size={15} aria-hidden="true" />
            {discoveryProfile ? `${discoveryProfile.provider} · ${discoveryProfile.model}` : "Not configured"}
          </strong>
        </div>
        <div>
          <span>Safe mode</span>
          <strong>{system?.discoveryPolicy.safeMode ? "On" : "Off"}</strong>
        </div>
        <div>
          <span>MCP</span>
          <strong className={mcpStatus?.configured ? "ok-text" : "warn-text"}>
            {mcpStatus?.configured ? <MonitorCheck size={15} aria-hidden="true" /> : <MonitorX size={15} aria-hidden="true" />}
            {mcpStatus?.status ?? "Unknown"}
          </strong>
        </div>
      </div>
    </section>
  );
}
