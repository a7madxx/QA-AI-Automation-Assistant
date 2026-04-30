# 03 — Version Roadmap

This roadmap shows the platform versions and their features.

The goal is to build value in the right order.

## Version 0.1 — Project foundation

### Goal
Create the Python backend foundation and repository structure.

### Features

- Python project scaffold
- FastAPI backend or Streamlit prototype decision
- configuration loader
- logging system
- artifact storage system
- stage registry data model
- model provider interface
- fake provider for testing
- basic file/folder layout

### Outputs

- backend starts successfully
- stages can be listed from registry
- artifact folders can be created
- config can be loaded
- fake provider can return mock structured output

### Not included

- real Playwright MCP connection
- real model API calls
- test generation
- TypeScript framework generation

## Version 0.2 — GUI shell and stage dashboard

### Goal
Create a visible stage-based GUI.

### Features

- stage list
- stage status cards
- run timeline panel
- log viewer
- config page
- model provider settings page
- placeholder artifact viewer
- backend endpoints for stages and runs

### Outputs

- user can open GUI
- user can see all planned stages
- user can start/stop placeholder stages
- stage registry drives the UI

### Not included

- real browser discovery
- code generation

## Version 0.3 — Model provider registry

### Goal
Connect API-key model providers through a modular router.

### Features

- model profile config
- provider registry
- Gemini provider first
- placeholders for Kimi, DeepSeek, GLM
- model call logging
- structured JSON response runner
- retry and validation wrapper

### Initial profiles

```yaml
discovery_reasoning:
  provider: gemini
  model: gemini-3.1-pro

hard_reasoning:
  provider: deepseek
  model: deepseek-v4-pro

long_tool_use:
  provider: kimi
  model: kimi-k2-thinking

agentic_engineering:
  provider: zai
  model: glm-5.1
```

### Outputs

- GUI can show configured providers
- backend can run a test model call
- model calls are logged in `model.calls.jsonl`

## Version 0.4 — Playwright MCP connection

### Goal
Connect Python backend to Playwright MCP.

### Features

- MCP connection settings
- connection health check
- browser session status
- simple navigation test
- snapshot capture test
- GUI status panel

### Outputs

- user can verify Playwright MCP is reachable
- backend can open a URL through MCP
- backend can store snapshot artifacts

## Version 0.5 — Runtime discovery MVP

### Goal
Run safe app discovery and produce raw observations.

### Features

- environment URL configuration
- role/session configuration
- safe exploration policy
- seed URL list
- discovery run worker
- raw event logging
- snapshot index
- DOM/accessibility observation storage
- loop detection
- safe-action filtering

### Outputs

- `exploration.events.jsonl`
- `snapshot.index.json`
- `dom.observations.json`

### Not included

- final app-map generation quality
- test generation

## Version 0.6 — App-map artifacts

### Goal
Convert raw discovery output into structured app knowledge.

### Features

- navigation tree builder
- route observations builder
- page catalog builder
- role access map
- basic page classification
- GUI artifact viewer

### Outputs

- `navigation.tree.json`
- `route.observations.json`
- `page.catalog.json`
- `role.access.map.json`

## Version 0.7 — Component and locator registry

### Goal
Build reusable component catalog and locator registry.

### Features

- component extraction
- locator candidate generation
- locator confidence scoring
- locator risk flags
- locator review queue
- manual locator override file
- GUI review table

### Outputs

- `component.catalog.json`
- `locator.registry.json`
- `locator.review.queue.json`
- `manual.locator.overrides.json`

## Version 0.8 — Playwright Codegen helper

### Goal
Use Playwright Codegen as a manual seeding and locator improvement helper.

### Features

- import raw Codegen output
- parse Codegen actions
- extract locators
- extract assertions
- create flow seed artifacts
- update locator review queue

### Outputs

- `codegen.raw.spec.ts`
- `codegen.actions.json`
- `codegen.locators.json`
- `flow.seed.json`

### Important

Codegen is not the final test generator.

## Version 0.9 — TypeScript framework generation

### Goal
Generate the base Playwright framework from approved app-map artifacts.

### Features

- generated TypeScript Playwright project scaffold
- page object generator
- component object generator
- flow generator
- assertion helper generator
- fixture generator
- registry generator
- TypeScript validation

### Outputs

- `generated-tests/package.json`
- `generated-tests/playwright.config.ts`
- `generated-tests/src/pages/*.ts`
- `generated-tests/src/components/*.ts`
- `generated-tests/src/flows/*.ts`
- `generated-tests/src/assertions/*.ts`
- `generated-tests/src/fixtures/*.ts`
- `generated-tests/src/registry/*.ts`

## Version 1.0 — Discovery-to-framework MVP

### Goal
Complete the first production-useful milestone.

### Features

- GUI stage orchestration
- model provider routing
- Playwright MCP discovery
- app-map artifacts
- locator registry
- artifact review
- TypeScript framework generation
- validation report

### Success criteria

A user can:

1. configure a target web app
2. configure a model provider
3. connect Playwright MCP
4. run discovery
5. review discovered pages/components/locators
6. generate a TypeScript Playwright framework
7. validate generated code

## Version 1.1 — English/Arabic test request intake

### Goal
Add natural language test request support after app-map exists.

### Features

- English/Arabic language detection
- request normalization
- normalized English intent
- scenario artifact generation
- missing-info detection
- GUI form for test request

### Outputs

- `test.request.json`
- `scenario.normalized.json`
- `scenario.issues.json`

## Version 1.2 — Scenario-to-app mapping

### Goal
Map natural-language scenarios to discovered app artifacts.

### Features

- scenario-to-page mapping
- scenario-to-component mapping
- role inference
- missing page/component detection
- mapping confidence
- blockers report

### Outputs

- `scenario.mapping.json`
- `scenario.blockers.json`

## Version 1.3 — Test generation

### Goal
Generate specs in the correct TypeScript Playwright structure.

### Features

- generation planner
- spec generator
- flow updater
- assertion updater
- duplicate test detection
- GUI preview before write

### Outputs

- `generation.plan.json`
- `tests/generated/*.spec.ts`
- updated flows/assertions if needed

## Version 1.4 — Test execution and evidence

### Goal
Run generated tests and collect evidence.

### Features

- run selected test
- run all generated tests
- collect Playwright report
- collect traces/videos/screenshots
- GUI run result panel

### Outputs

- `execution.report.json`
- traces/videos/screenshots

## Version 1.5 — Drift detection

### Goal
Detect changes between app versions.

### Features

- compare current app-map with previous baseline
- route diff
- page diff
- locator confidence diff
- component diff
- role access diff
- GUI drift report

### Outputs

- `drift.report.json`

## Version 2.0 — Local Ollama support

### Goal
Add resource-friendly local model support.

### Features

- Ollama provider
- two-model local setup
- `qwen3:14b` or `qwen3:8b` for general reasoning
- `bge-m3` for embeddings
- local semantic search
- model fallback rules

### Outputs

- local model profile config
- embedding index
- local matching support

## Version 2.1 — Task management integration

### Goal
Add future story/testcase ingestion from task management systems.

### Features

- task management adapter or MCP
- story extraction
- acceptance criteria extraction
- generated scenario suggestions
- traceability matrix

### Outputs

- `story.raw.json`
- `story.analysis.json`
- `traceability.matrix.json`

## Version 2.2 — Advanced automation intelligence

### Goal
Improve recommendations and maintenance.

### Features

- automation suitability scoring
- risk-based prioritization
- historical failure learning
- flaky locator analysis
- manual review prediction
- test suite optimization

## Version 3.0 — Team-ready platform

### Goal
Make the platform usable by a QA team.

### Features

- multi-project support
- users/roles
- audit logs
- shared artifact baselines
- CI integration
- export reports
- approval workflow
- project templates
