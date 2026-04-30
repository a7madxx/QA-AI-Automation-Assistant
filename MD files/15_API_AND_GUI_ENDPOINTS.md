# 15 — API and GUI Endpoints

This file defines the initial backend API shape for the GUI.

## 1. Stage endpoints

### List stages

```http
GET /api/stages
```

Response:

```json
{
  "stages": [
    {
      "id": "discover-app",
      "name": "Discover App",
      "status": "ready",
      "category": "discovery"
    }
  ]
}
```

### Get stage detail

```http
GET /api/stages/{stage_id}
```

### Run stage

```http
POST /api/stages/{stage_id}/run
```

Body:

```json
{
  "projectId": "default",
  "options": {}
}
```

## 2. Run endpoints

### List runs

```http
GET /api/runs
```

### Get run detail

```http
GET /api/runs/{run_id}
```

### Get run logs

```http
GET /api/runs/{run_id}/logs
```

### Cancel run

```http
POST /api/runs/{run_id}/cancel
```

## 3. Model endpoints

### Get model config

```http
GET /api/models/config
```

### Save model profile

```http
POST /api/models/profiles
```

### Test provider connection

```http
POST /api/models/providers/{provider_id}/test
```

### List model calls

```http
GET /api/models/calls?runId=run-001
```

## 4. MCP endpoints

### Get MCP status

```http
GET /api/mcp/status
```

### Test MCP connection

```http
POST /api/mcp/test
```

### Start MCP server if managed

```http
POST /api/mcp/start
```

### Stop MCP server if managed

```http
POST /api/mcp/stop
```

## 5. Artifact endpoints

### List artifacts for run

```http
GET /api/artifacts?runId=run-001
```

### Get artifact

```http
GET /api/artifacts/{run_id}/{artifact_path}
```

### Save manual override

```http
POST /api/artifacts/{run_id}/overrides
```

## 6. Discovery endpoints

### Start discovery

```http
POST /api/discovery/run
```

Body:

```json
{
  "roleId": "admin",
  "seedPaths": ["/dashboard"],
  "safeMode": true
}
```

### Get discovery progress

```http
GET /api/discovery/runs/{run_id}/progress
```

Response:

```json
{
  "runId": "run-001",
  "status": "running",
  "currentUrl": "/tasks",
  "discoveredPages": 12,
  "discoveredLocators": 84,
  "blockedActions": 5
}
```

## 7. Generation endpoints

### Generate framework plan

```http
POST /api/generation/framework/plan
```

### Generate framework files

```http
POST /api/generation/framework/run
```

### Preview generated file

```http
GET /api/generation/preview?path=generated-tests/src/pages/TaskListPage.ts
```

## 8. Validation endpoints

### Run validation

```http
POST /api/validation/run
```

### Get validation report

```http
GET /api/validation/{run_id}
```

## 9. Test request endpoints later

### Normalize test request

```http
POST /api/test-requests/normalize
```

Body:

```json
{
  "text": "ضيف تيست لإنشاء تاسك والتأكد إن رسالة النجاح ظهرت"
}
```

### Map scenario

```http
POST /api/scenarios/{scenario_id}/map
```

### Generate test

```http
POST /api/scenarios/{scenario_id}/generate-test
```

## 10. Frontend pages mapped to endpoints

| Page | Main endpoints |
|---|---|
| Dashboard | `/api/stages`, `/api/runs` |
| Models | `/api/models/config`, `/api/models/providers/*/test` |
| MCP | `/api/mcp/status`, `/api/mcp/test` |
| Discovery | `/api/discovery/run`, `/api/discovery/runs/*/progress` |
| Artifacts | `/api/artifacts` |
| Generation | `/api/generation/*` |
| Validation | `/api/validation/*` |
| Runs | `/api/runs` |

## 11. Realtime updates

For later versions, use WebSocket or Server-Sent Events.

Endpoint:

```http
GET /api/runs/{run_id}/events
```

Events:

```json
{
  "type": "stage_status_changed",
  "stageId": "discover-app",
  "status": "running"
}
```

## 12. Final API rule

The GUI should call APIs.

Do not put pipeline logic in the frontend.
