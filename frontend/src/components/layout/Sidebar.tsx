import {
  Activity,
  Boxes,
  FileJson,
  Gauge,
  Settings,
  SlidersHorizontal,
  TerminalSquare
} from "lucide-react";

import { usePlatformStore, type PlatformPage } from "../../state/platformStore";

const navItems = [
  { label: "Dashboard", icon: Gauge },
  { label: "Models", icon: SlidersHorizontal },
  { label: "MCP", icon: TerminalSquare },
  { label: "Artifacts", icon: FileJson },
  { label: "Generation", icon: Boxes },
  { label: "Runs", icon: Activity },
  { label: "Settings", icon: Settings }
];

export function Sidebar() {
  const currentPage = usePlatformStore((state) => state.currentPage);
  const setCurrentPage = usePlatformStore((state) => state.setCurrentPage);

  return (
    <aside className="sidebar">
      <div className="brand">
        <div className="brand-mark">QA</div>
        <div>
          <strong>QA AI</strong>
          <span>Automation Platform</span>
        </div>
      </div>

      <nav className="nav-list" aria-label="Main">
        {navItems.map((item) => {
          const Icon = item.icon;
          const active = item.label === currentPage;
          return (
            <button
              key={item.label}
              className={active ? "nav-item active" : "nav-item"}
              type="button"
              onClick={() => setCurrentPage(item.label as PlatformPage)}
              title={item.label}
            >
              <Icon size={17} aria-hidden="true" />
              <span>{item.label}</span>
            </button>
          );
        })}
      </nav>
    </aside>
  );
}
