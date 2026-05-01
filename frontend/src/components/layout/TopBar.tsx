import { RefreshCcw, ServerCog } from "lucide-react";

export function TopBar({
  title = "Stage Dashboard",
  subtitle = "Local scaffold - stage registry - artifact-backed runs",
  onRefresh
}: {
  title?: string;
  subtitle?: string;
  onRefresh: () => void;
}) {
  return (
    <header className="topbar">
      <div>
        <h1>{title}</h1>
        <p>{subtitle}</p>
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
