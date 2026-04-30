# 14 — Python Backend Design

This file describes the Python backend.

## 1. Backend responsibility

The backend owns:

- GUI API
- stage registry
- run orchestration
- model routing
- MCP connection
- artifact store
- validation
- generation
- logs

## 2. Recommended framework

Recommended production path:

```txt
FastAPI backend + React frontend
```

Prototype option:

```txt
Streamlit
```

Use FastAPI + React if you want a serious expandable GUI.

## 3. Backend app layout

```txt
backend/app/
  main.py
  api/
  core/
  schemas/
  stages/
  providers/
  workers/
  discovery/
  generators/
  validators/
  services/
```

## 4. Main FastAPI app

```python
from fastapi import FastAPI

from app.api import routes_stages, routes_runs, routes_models, routes_mcp

app = FastAPI(title="QA AI Platform")

app.include_router(routes_stages.router, prefix="/api/stages")
app.include_router(routes_runs.router, prefix="/api/runs")
app.include_router(routes_models.router, prefix="/api/models")
app.include_router(routes_mcp.router, prefix="/api/mcp")
```

## 5. Core data models

### StageDefinition

```python
from pydantic import BaseModel

class StageAction(BaseModel):
    id: str
    label: str
    dangerous: bool = False

class StageDefinition(BaseModel):
    id: str
    name: str
    description: str
    category: str
    enabled: bool = True
    depends_on: list[str] = []
    inputs: list[str] = []
    outputs: list[str] = []
    actions: list[StageAction] = []
```

### StageRunStatus

```python
class StageRunStatus(BaseModel):
    stage_id: str
    status: str
    started_at: str | None = None
    completed_at: str | None = None
    error: str | None = None
```

## 6. Worker interface

```python
from abc import ABC, abstractmethod

class WorkerResult(BaseModel):
    status: str
    artifacts: list[str] = []
    warnings: list[str] = []
    errors: list[str] = []

class BaseWorker(ABC):
    stage_id: str

    @abstractmethod
    async def run(self, context: "RunContext") -> WorkerResult:
        pass
```

## 7. Run context

```python
class RunContext(BaseModel):
    run_id: str
    project_root: str
    run_dir: str
    artifact_dir: str
    config: dict
    requested_stage: str
```

## 8. Artifact store

```python
class ArtifactStore:
    def __init__(self, root: Path):
        self.root = root

    def write_json(self, relative_path: str, data: dict) -> Path:
        ...

    def read_json(self, relative_path: str) -> dict:
        ...

    def append_jsonl(self, relative_path: str, event: dict) -> None:
        ...

    def exists(self, relative_path: str) -> bool:
        ...
```

## 9. Stage executor

```python
class StageExecutor:
    def __init__(self, registry: StageRegistry, workers: dict[str, BaseWorker]):
        self.registry = registry
        self.workers = workers

    async def run_stage(self, stage_id: str, context: RunContext) -> WorkerResult:
        # validate dependencies
        # run worker
        # write status
        # return result
        ...
```

## 10. Model service

```python
class ModelService:
    def __init__(self, router: ModelRouter):
        self.router = router

    async def generate_json(self, profile_id: str, task: str, prompt: str, schema: dict) -> dict:
        ...
```

## 11. MCP service

```python
class MCPService:
    async def connect(self) -> bool:
        ...

    async def navigate(self, url: str) -> dict:
        ...

    async def snapshot(self) -> dict:
        ...

    async def click(self, ref: str) -> dict:
        ...
```

## 12. Generator service

```python
class TypeScriptGeneratorService:
    def generate_page(self, page_artifact: dict, locators: list[dict]) -> str:
        ...

    def generate_component(self, component_artifact: dict) -> str:
        ...

    def generate_flow(self, flow_seed: dict) -> str:
        ...
```

## 13. Logging

Write logs to:

```txt
run.events.jsonl
model.calls.jsonl
mcp.events.jsonl
```

Every log event should include:

- timestamp
- runId
- stageId
- level
- message
- metadata

## 14. Error handling

Use structured errors:

```json
{
  "errorCode": "MCP_CONNECTION_FAILED",
  "stageId": "connect-playwright-mcp",
  "message": "Could not connect to Playwright MCP server",
  "suggestedAction": "Check MCP server command and retry"
}
```

## 15. Backend commands

For local development:

```bash
cd backend
uvicorn app.main:app --reload
```

Optional CLI later:

```bash
qa-ai run-stage discover-app
qa-ai run-stage build-app-map
qa-ai run-pipeline discovery-to-framework
```

## 16. Final backend rule

The backend should be usable by both:

- GUI
- CLI

Do not put orchestration logic only in frontend components.
