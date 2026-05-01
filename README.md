# QA AI Automation Assistant

This repository is being built from the blueprint Markdown files in the root.

Current implementation target:

- Python FastAPI backend/orchestrator
- Dynamic stage registry
- Artifact-backed run folders
- Fake worker execution for scaffold-only stages
- Model provider registry with a fake smoke call and `logs/model.calls.jsonl`
- Playwright MCP connection health check
- Runtime discovery MVP through Playwright MCP
- React stage dashboard shell
- Multi-system target registry

Not implemented yet:

- App-map/component/locator builders after raw discovery
- Real model provider calls
- TypeScript framework generation
- English/Arabic test generation

## Backend

```bash
cd backend
python -m pip install -e .[dev]
python -m uvicorn app.main:app --reload
```

Secrets belong in `.env`, not artifacts. The first ASAS LMS target system is configured in
`config/systems.json` and references these environment variables:

```env
GEMINI_API_KEY=
ASAS_LMS_ADMIN_USERNAME=
ASAS_LMS_ADMIN_PASSWORD=
```

The backend prefers root `.env` and also loads `runs/.env` as a fallback for local-only secrets.

## Playwright MCP

Playwright MCP settings live in:

- `config/mcp.json`
- `config/playwright-mcp.config.json`

The health check endpoint is:

```http
POST /api/mcp/test
```

## Frontend

```bash
cd frontend
npm install
npm run dev
```
