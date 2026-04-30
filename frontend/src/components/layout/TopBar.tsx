import { RefreshCcw, ServerCog } from "lucide-react";

export function TopBar({ onRefresh }: { onRefresh: () => void }) {
  return (
    <header className="topbar">
      <div>
        <h1>Stage Dashboard</h1>
        <p>Local scaffold · fake workers · artifact-backed runs</p>
      </div>
      <div className="topbar-actions">
        <div className="connection-chip" title="Backend API">
          <ServerCog size={16} aria-hidden="true" />
          <span>Backend API</span>
        </div>
        <button className="icon-button text-button" type="button" onClick={onRefresh} title="Refresh">
          <RefreshCcw size={16} aria-hidden="true" />
          <span>Refresh</span>
        </button>
      </div>
    </header>
  );
}

