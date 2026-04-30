# 07 — Playwright MCP Discovery

This file defines how Playwright MCP fits into the platform.

## 1. Role of Playwright MCP

Playwright MCP is the browser tool layer.

It is responsible for:

- opening pages
- interacting with the browser
- returning structured snapshots
- clicking/filling/navigating when instructed

It is not responsible for:

- deciding the whole pipeline
- storing long-term app knowledge
- generating final test framework files
- replacing the Python orchestrator

## 2. Correct control loop

```txt
Python discovery worker
→ asks model to reason over current state
→ calls Playwright MCP tool
→ receives snapshot/observation
→ stores event
→ updates state graph
→ repeats until stopping criteria
```

## 3. Discovery inputs

### `project.config.json`

```json
{
  "schemaVersion": "1.0.0",
  "projectName": "Company Task System",
  "environment": "staging",
  "baseUrl": "https://staging.example.com",
  "generatedTestsPath": "generated-tests"
}
```

### `roles.auth.json`

```json
{
  "schemaVersion": "1.0.0",
  "roles": [
    {
      "roleId": "admin",
      "displayName": "Admin",
      "homePath": "/dashboard",
      "storageStatePath": "generated-tests/playwright/.auth/admin.json"
    }
  ]
}
```

### `exploration.policy.json`

```json
{
  "schemaVersion": "1.0.0",
  "safeMode": true,
  "maxDepth": 4,
  "maxActionsPerPage": 30,
  "maxVisitsPerState": 2,
  "seedPaths": ["/dashboard"],
  "allowedActionTypes": [
    "navigate",
    "click_non_destructive",
    "open_menu",
    "open_tab",
    "search",
    "filter",
    "sort",
    "open_details"
  ],
  "blockedTextPatterns": [
    "delete",
    "remove",
    "logout",
    "publish",
    "approve",
    "disable",
    "revoke"
  ]
}
```

## 4. Discovery outputs

Raw outputs:

```txt
exploration.events.jsonl
snapshot.index.json
dom.observations.json
```

Structured outputs after processing:

```txt
navigation.tree.json
route.observations.json
role.access.map.json
page.catalog.json
component.catalog.json
locator.registry.json
```

## 5. Discovery event schema

```json
{
  "timestamp": "2026-04-30T12:00:00Z",
  "runId": "run-2026-04-30-001",
  "roleId": "admin",
  "fromStateId": "STATE-DASHBOARD",
  "actionType": "click_non_destructive",
  "targetLabel": "Tasks",
  "targetRole": "link",
  "targetRef": "e14",
  "result": "success",
  "toStateId": "STATE-TASKS-LIST",
  "url": "https://staging.example.com/tasks",
  "safetyDecision": "allowed"
}
```

## 6. Observation schema

```json
{
  "stateId": "STATE-TASKS-LIST",
  "url": "/tasks",
  "roleId": "admin",
  "pageTitle": "Tasks",
  "headings": ["Tasks"],
  "visibleActions": [
    {
      "label": "Create Task",
      "role": "button",
      "candidateLocator": "page.getByRole('button', { name: 'Create Task' })"
    }
  ],
  "forms": [],
  "tables": [
    {
      "name": "Tasks table",
      "columns": ["Title", "Status", "Owner", "Actions"]
    }
  ],
  "tabs": [],
  "modals": [],
  "classificationHints": ["list-page", "data-table", "primary-create-action"]
}
```

## 7. State identity

Do not identify a state only by URL.

Use:

```txt
route + heading + role + modal + tab + entity context
```

Example:

```txt
/tasks | Tasks | admin | no-modal | default-tab | no-entity
```

## 8. Exploration strategy

Use hybrid exploration.

### 8.1 Seeded exploration

Start with known seed URLs:

- dashboard
- main menu pages
- manually configured high-value paths

### 8.2 Guided exploration

Explore in this order:

1. top navigation
2. side navigation
3. breadcrumbs
4. tabs
5. cards
6. tables/details links
7. filters/search
8. non-destructive forms

### 8.3 Bounded exploration

Only after safe high-signal navigation is done, open unknown safe links.

## 9. Safety classifier

Before any click, classify the action:

```txt
safe
requires_confirmation
blocked
unknown
```

Blocked examples:

- Delete
- Remove
- Logout
- Publish
- Approve final
- Revoke access
- Disable user

Unknown actions should not be clicked in safe mode.

## 10. Discovery stopping conditions

Stop when:

- max depth reached
- no new states discovered
- repeated loops detected
- action budget reached
- safety risk reached
- role session expired
- user manually stops the run

## 11. Page classification

Convert states into page entities.

Page types:

```txt
dashboard
list
details
create_form
edit_form
settings
wizard
modal_flow
report
auth
unknown
```

## 12. Component extraction

Detected component types:

```txt
TopNav
SideNav
DataTable
FilterPanel
SearchBar
Tabs
Modal
Toast
Pagination
WizardStepper
DatePicker
ConfirmationDialog
```

## 13. Locator ranking

Preferred order:

```txt
1. getByRole
2. getByLabel
3. getByPlaceholder
4. getByText
5. getByTestId
6. CSS fallback
7. XPath emergency fallback
```

Each locator gets:

- confidence
- strategy
- risk flags
- evidence

## 14. Risk flags

Examples:

```txt
position_based
text_may_change
dynamic_id
multiple_matches
css_fallback
xpath_fallback
needs_testid
inside_virtualized_table
```

## 15. GUI discovery progress

The GUI should show:

- active role
- current URL
- discovered pages count
- discovered locators count
- blocked actions count
- current action
- latest snapshot summary
- stop button

## 16. Important implementation rule

Do not let the model directly execute an unlimited sequence of MCP actions.

The Python worker must enforce:

- max action count
- max depth
- allowed/blocked action rules
- logging
- state tracking
- safe mode

## 17. Final discovery goal

The first milestone is successful when discovery creates reviewable app-map artifacts, even if they are not perfect.

Perfect test generation is not expected in the discovery milestone.
