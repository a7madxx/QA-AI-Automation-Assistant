# Playwright MCP Connection

The platform reads MCP client settings from `config/mcp.json`.

The default client starts Playwright MCP over stdio:

```json
{
  "command": "npx",
  "args": [
    "@playwright/mcp@0.0.72",
    "--config",
    "config/playwright-mcp.config.json"
  ]
}
```

Browser/runtime behavior is configured in `config/playwright-mcp.config.json`.
The local setup is intentionally headed so the browser is visible during discovery.

Useful local endpoints:

```http
GET /api/mcp/status
POST /api/mcp/test
POST /api/stages/connect-playwright-mcp/run
```

`/api/mcp/status` checks configuration only.

`/api/mcp/test` starts the MCP server briefly, initializes it through the MCP Python SDK, lists tools, then closes the session.

The `connect-playwright-mcp` stage writes:

```txt
runs/<system-id>/<run-id>/artifacts/integration/mcp.connection.status.json
```

Secrets are not passed to the MCP subprocess during the health check.
