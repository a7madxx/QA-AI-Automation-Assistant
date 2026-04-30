# 10 — Pipeline Stages Detailed

This file describes every stage in the final system.

## Stage 1 — Configure Project

### Purpose
Create project-level configuration.

### Inputs

- project name
- base URL
- environment name
- generated tests path
- run path

### Outputs

- `project.config.json`

### Worker

`ConfigureProjectWorker`

### GUI

Project Settings page.

## Stage 2 — Configure Models

### Purpose
Configure model providers and profiles.

### Inputs

- provider names
- API keys
- model names
- model profile assignments

### Outputs

- `model.config.json`
- `model.connection.status.json`

### Worker

`ConfigureModelsWorker`

### GUI

Models page.

## Stage 3 — Connect Playwright MCP

### Purpose
Verify that Playwright MCP is reachable and usable.

### Inputs

- MCP server command or URL
- browser configuration

### Outputs

- `mcp.connection.status.json`
- optional test snapshot

### Worker

`ConnectPlaywrightMCPWorker`

## Stage 4 — Configure Roles and Sessions

### Purpose
Define user roles and browser storage states.

### Inputs

- role names
- storage state files
- home paths

### Outputs

- `roles.auth.json`
- `session.inventory.json`

### Worker

`ConfigureRolesWorker`

## Stage 5 — Configure Exploration Policy

### Purpose
Define how discovery is allowed to explore the app.

### Inputs

- seed paths
- max depth
- blocked patterns
- safe mode
- action limits

### Outputs

- `exploration.policy.json`

### Worker

`ConfigureExplorationPolicyWorker`

## Stage 6 — Runtime Discovery

### Purpose
Use Playwright MCP to explore the app.

### Inputs

- `project.config.json`
- `roles.auth.json`
- `exploration.policy.json`
- `model.config.json`

### Outputs

- `exploration.events.jsonl`
- `snapshot.index.json`
- `dom.observations.json`

### Worker

`RuntimeDiscoveryWorker`

### Uses AI?

Yes, for discovery reasoning and ambiguous next-action decisions.

### Uses Playwright MCP?

Yes.

### Safety

Must enforce safe mode and blocked actions.

## Stage 7 — Build App Map

### Purpose
Convert raw observations into app structure.

### Inputs

- `exploration.events.jsonl`
- `dom.observations.json`

### Outputs

- `navigation.tree.json`
- `route.observations.json`
- `role.access.map.json`
- `page.catalog.json`

### Worker

`BuildAppMapWorker`

### Uses AI?

Partly. Deterministic graph building first, AI for page classification and naming.

## Stage 8 — Build Component Catalog

### Purpose
Detect reusable UI components.

### Inputs

- `dom.observations.json`
- `page.catalog.json`

### Outputs

- `component.catalog.json`

### Worker

`BuildComponentCatalogWorker`

### Uses AI?

Yes, for semantic classification and grouping.

## Stage 9 — Build Locator Registry

### Purpose
Create stable locators with confidence scoring.

### Inputs

- `dom.observations.json`
- `page.catalog.json`
- `component.catalog.json`

### Outputs

- `locator.registry.json`
- `locator.review.queue.json`

### Worker

`BuildLocatorRegistryWorker`

### Uses AI?

Mostly deterministic. AI can explain ambiguous risks.

## Stage 10 — Review Artifacts

### Purpose
Let humans review and override generated app knowledge.

### Inputs

- `page.catalog.json`
- `component.catalog.json`
- `locator.registry.json`
- review queue files

### Outputs

- manual override files
- approval status

### Worker

`ReviewArtifactsWorker`

### GUI

Artifact Review page and Locator Review table.

## Stage 11 — Import Playwright Codegen Flow

### Purpose
Use manual Codegen output as evidence.

### Inputs

- `codegen.raw.spec.ts`
- optional flow metadata

### Outputs

- `codegen.actions.json`
- `codegen.locators.json`
- `codegen.assertions.json`
- `flow.seed.json`

### Worker

`ImportCodegenWorker`

### Uses AI?

Optional. Deterministic parser first, AI only for semantic naming.

## Stage 12 — Plan Framework Generation

### Purpose
Decide what TypeScript files should be created or updated.

### Inputs

- `page.catalog.json`
- `component.catalog.json`
- `locator.registry.json`
- manual overrides

### Outputs

- `generation.plan.json`

### Worker

`PlanFrameworkGenerationWorker`

## Stage 13 — Generate TypeScript Framework

### Purpose
Generate TypeScript Playwright framework files.

### Inputs

- `generation.plan.json`
- approved app-map artifacts

### Outputs

- pages
- components
- flows
- assertions
- fixtures
- registries

### Worker

`GenerateFrameworkWorker`

### Important

Generated files must follow design patterns.

## Stage 14 — Validate Framework

### Purpose
Validate generated framework quality.

### Inputs

- generated TypeScript files
- artifacts

### Outputs

- `validation.report.json`

### Checks

- schema validation
- locator threshold validation
- TypeScript compile
- Playwright test list
- file placement
- naming

## Stage 15 — Add English/Arabic Test Request

### Purpose
Later stage for natural-language test generation.

### Inputs

- user request in English or Arabic
- existing app-map artifacts

### Outputs

- `test.request.json`
- `scenario.normalized.json`
- `scenario.issues.json`

### Worker

`NormalizeTestRequestWorker`

## Stage 16 — Map Scenario to App

### Purpose
Map normalized scenario to existing app artifacts.

### Inputs

- `scenario.normalized.json`
- `page.catalog.json`
- `component.catalog.json`
- `locator.registry.json`

### Outputs

- `scenario.mapping.json`
- `scenario.blockers.json`

### Worker

`MapScenarioWorker`

## Stage 17 — Generate Test

### Purpose
Generate test spec in the correct folder and design pattern.

### Inputs

- `scenario.mapping.json`
- `generation.plan.json`
- generated framework files

### Outputs

- `tests/generated/*.spec.ts`
- updated flows/assertions if required

### Worker

`GenerateTestWorker`

## Stage 18 — Run Tests

### Purpose
Execute generated tests.

### Inputs

- selected test file
- generated-tests project

### Outputs

- `execution.report.json`
- traces
- screenshots
- videos

### Worker

`RunTestsWorker`

## Stage 19 — Drift Detection

### Purpose
Compare current discovery artifacts with previous baseline.

### Inputs

- previous app-map artifacts
- current app-map artifacts

### Outputs

- `drift.report.json`

### Worker

`DetectDriftWorker`

## Stage 20 — Future Task Management Integration

### Purpose
Later, connect to task management system and generate scenarios from stories.

### Inputs

- user stories
- acceptance criteria
- comments
- attachments

### Outputs

- `story.raw.json`
- `story.analysis.json`
- `traceability.matrix.json`

## Final pipeline order

```txt
Configure Project
→ Configure Models
→ Connect Playwright MCP
→ Configure Roles/Sessions
→ Configure Exploration Policy
→ Runtime Discovery
→ Build App Map
→ Build Component Catalog
→ Build Locator Registry
→ Review Artifacts
→ Optional Codegen Helper
→ Plan Framework Generation
→ Generate Framework
→ Validate Framework
→ Add Test Request later
→ Map Scenario later
→ Generate Test later
→ Run Tests
→ Detect Drift
```
