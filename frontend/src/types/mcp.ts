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

