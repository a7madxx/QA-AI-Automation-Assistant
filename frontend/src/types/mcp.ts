export type MCPStatusResponse = {
  configured: boolean;
  connected: boolean;
  status: string;
  activeClientId?: string | null;
  displayName?: string | null;
  command?: string | null;
  resolvedCommand?: string | null;
  args: string[];
  message: string;
};

export type MCPClientConfig = {
  id: string;
  displayName: string;
  transport: string;
  command: string;
  args: string[];
  cwd: string;
  timeoutMs: number;
  enabled: boolean;
};

export type MCPConfig = {
  schemaVersion: string;
  activeClientId: string;
  clients: MCPClientConfig[];
};

export type MCPTestResponse = {
  configured: boolean;
  connected: boolean;
  status: string;
  activeClientId?: string | null;
  displayName?: string | null;
  toolCount: number;
  tools: string[];
  latencyMs?: number | null;
  message: string;
  error?: string | null;
};
