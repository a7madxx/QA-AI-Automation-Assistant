export type SecretStatus = {
  env: string;
  configured: boolean;
};

export type RoleStatus = {
  roleId: string;
  displayName: string;
  homePath: string;
  enabled: boolean;
  username?: SecretStatus | null;
  password?: SecretStatus | null;
  storageStatePath?: string | null;
};

export type ConditionalDiscoveryRule = {
  actionTextPattern: string;
  allowWhenTextPattern: string;
  description: string;
};

export type DiscoveryPolicyConfig = {
  schemaVersion: string;
  safeMode: boolean;
  maxDepth: number;
  maxActionsPerPage: number;
  maxVisitsPerState: number;
  seedPaths: string[];
  allowedActionTypes: string[];
  blockedTextPatterns: string[];
  conditionalRules: ConditionalDiscoveryRule[];
};

export type TargetSystemView = {
  id: string;
  name: string;
  environment: string;
  baseUrl: string;
  generatedTestsPath: string;
  runsPath: string;
  roles: RoleStatus[];
  discoveryPolicy: DiscoveryPolicyConfig;
};

export type ActiveSystemResponse = {
  system: TargetSystemView;
};

