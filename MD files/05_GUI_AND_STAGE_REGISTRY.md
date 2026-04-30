# 05 — GUI and Stage Registry

The GUI is central to this system.

It should expose the pipeline as a set of visible stages.

## 1. GUI purpose

The GUI should allow the user to:

- configure the project
- configure model providers
- check Playwright MCP connection
- start discovery
- view discovered pages/routes/components
- review locators
- import Playwright Codegen output
- generate framework files
- validate outputs
- later add English/Arabic tests
- run tests
- inspect drift between runs

## 2. GUI design principle

The frontend must not hardcode every stage.

The backend should expose a stage registry.

The frontend renders whatever the backend returns.

## 3. Stage definition schema

```json
{
  "id": "discover-app",
  "name": "Discover App",
  "description": "Use Playwright MCP to explore the target application safely.",
  "category": "discovery",
  "enabled": true,
  "status": "ready",
  "dependsOn": ["connect-playwright-mcp", "configure-models"],
  "inputs": [
    "project.config.json",
    "model.config.json",
    "exploration.policy.json"
  ],
  "outputs": [
    "exploration.events.jsonl",
    "dom.observations.json"
  ],
  "actions": [
    {
      "id": "run",
      "label": "Run Discovery",
      "dangerous": false
    }
  ]
}
```

## 4. Stage statuses

Use these statuses everywhere:

```txt
not_started
blocked
ready
running
needs_review
failed
completed
skipped
```

## 5. Stage categories

Recommended categories:

```txt
setup
integration
discovery
artifact
review
generation
validation
execution
maintenance
```

## 6. Initial stages

### 6.1 Configure Project

Purpose:

- set project name
- set app base URL
- set environment name
- set artifact path
- set generated-tests path

Outputs:

- `project.config.json`

### 6.2 Configure Models

Purpose:

- add API keys
- choose active model profiles
- test provider connection

Outputs:

- `model.config.json`

### 6.3 Connect Playwright MCP

Purpose:

- connect to MCP server
- verify browser tools are reachable
- run a simple test navigation

Outputs:

- `mcp.connection.status.json`

### 6.4 Configure Roles/Sessions

Purpose:

- define roles
- upload or create storage state files
- map role to start URL

Outputs:

- `roles.auth.json`
- `session.inventory.json`

### 6.5 Configure Exploration Policy

Purpose:

- choose safe mode
- add seed URLs
- block dangerous actions
- set max depth

Outputs:

- `exploration.policy.json`

### 6.6 Discover App

Purpose:

- run Playwright MCP exploration
- capture raw observations

Outputs:

- `exploration.events.jsonl`
- `snapshot.index.json`
- `dom.observations.json`

### 6.7 Build App Map

Purpose:

- convert raw observations to structured app map

Outputs:

- `navigation.tree.json`
- `route.observations.json`
- `page.catalog.json`
- `role.access.map.json`

### 6.8 Build Locator Registry

Purpose:

- extract locator candidates
- rank locator confidence
- create review queue

Outputs:

- `locator.registry.json`
- `locator.review.queue.json`

### 6.9 Import Codegen Flow

Purpose:

- import manual Codegen recording
- improve low-confidence locators
- create flow seeds

Outputs:

- `codegen.actions.json`
- `codegen.locators.json`
- `flow.seed.json`

### 6.10 Review Artifacts

Purpose:

- review pages/components/locators
- approve or override values

Outputs:

- manual override files
- artifact approval status

### 6.11 Generate Framework

Purpose:

- generate TypeScript Playwright framework from approved artifacts

Outputs:

- generated page files
- generated component files
- generated flow files
- generated assertion files
- generated fixture files

### 6.12 Validate Framework

Purpose:

- validate generated TypeScript files
- run typecheck
- run Playwright test listing

Outputs:

- `validation.report.json`

### 6.13 Add Test Request

Purpose:

- later stage for English/Arabic input

Outputs:

- `test.request.json`
- `scenario.normalized.json`

### 6.14 Map Scenario

Purpose:

- map scenario to app artifacts

Outputs:

- `scenario.mapping.json`
- `scenario.blockers.json`

### 6.15 Generate Test

Purpose:

- generate spec from scenario mapping

Outputs:

- `tests/generated/*.spec.ts`

### 6.16 Run Tests

Purpose:

- execute generated tests
- collect evidence

Outputs:

- `execution.report.json`

### 6.17 Detect Drift

Purpose:

- compare app-map artifacts across runs

Outputs:

- `drift.report.json`

## 7. GUI pages

Recommended GUI pages:

```txt
Dashboard
Project Settings
Model Providers
MCP Connection
Roles & Sessions
Discovery
Artifacts
Locator Review
Codegen Helper
Framework Generation
Test Requests
Validation
Runs
Drift Reports
Settings
```

## 8. Dashboard layout

Dashboard should show:

- current project
- selected environment
- active model profiles
- MCP connection status
- latest discovery run
- artifact health
- locator review count
- validation status
- next recommended action

## 9. Artifact viewer requirements

The artifact viewer should support:

- JSON tree view
- table view for locators
- navigation tree visualization
- search/filter
- confidence badges
- risk flags
- approve/override buttons

## 10. Locator review table columns

```txt
Page
Element
Preferred locator
Strategy
Confidence
Risk flags
Status
Override action
```

## 11. Stage detail panel

For each stage, show:

- description
- dependencies
- inputs
- outputs
- current status
- latest logs
- run button
- retry button
- reset button if safe
- link to artifacts

## 12. Future-proofing rule

A new stage should be addable by adding a backend stage definition and worker.

The frontend should not need custom logic for every new stage unless the stage needs a specialized viewer.
