import {
  Activity,
  Boxes,
  FileJson,
  Gauge,
  Settings,
  SlidersHorizontal,
  TerminalSquare
} from "lucide-react";

const navItems = [
  { label: "Dashboard", icon: Gauge, active: true },
  { label: "Models", icon: SlidersHorizontal },
  { label: "MCP", icon: TerminalSquare },
  { label: "Artifacts", icon: FileJson },
  { label: "Generation", icon: Boxes },
  { label: "Runs", icon: Activity },
  { label: "Settings", icon: Settings }
];

export function Sidebar() {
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
          return (
            <button
              key={item.label}
              className={item.active ? "nav-item active" : "nav-item"}
              type="button"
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

