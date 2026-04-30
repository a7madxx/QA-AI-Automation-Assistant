# 09 — Artifacts and Schemas

Artifacts are the source of truth for the whole platform.

Every stage reads and writes artifacts.

## 1. Base artifact envelope

Every JSON artifact should include:

```json
{
  "schemaVersion": "1.0.0",
  "artifactType": "example",
  "runId": "run-2026-04-30-001",
  "generatedAt": "2026-04-30T12:00:00Z",
  "producer": "worker-id",
  "source": [],
  "data": {}
}
```

## 2. Run request

File:

```txt
run.request.json
```

```json
{
  "schemaVersion": "1.0.0",
  "artifactType": "run-request",
  "runId": "run-2026-04-30-001",
  "entryStage": "discover-app",
  "environment": "staging",
  "requestedBy": "local-user",
  "options": {
    "safeMode": true,
    "useModelProfile": "discovery_reasoning"
  }
}
```

## 3. Run status

File:

```txt
run.status.json
```

```json
{
  "schemaVersion": "1.0.0",
  "artifactType": "run-status",
  "runId": "run-2026-04-30-001",
  "status": "completed",
  "startedAt": "2026-04-30T12:00:00Z",
  "completedAt": "2026-04-30T12:20:00Z",
  "stages": [
    {
      "stageId": "discover-app",
      "status": "completed",
      "startedAt": "2026-04-30T12:01:00Z",
      "completedAt": "2026-04-30T12:10:00Z"
    }
  ]
}
```

## 4. Project config

File:

```txt
project.config.json
```

```json
{
  "schemaVersion": "1.0.0",
  "projectName": "Company Task System",
  "environment": "staging",
  "baseUrl": "https://staging.example.com",
  "generatedTestsPath": "generated-tests",
  "runsPath": "runs"
}
```

## 5. Model config

File:

```txt
model.config.json
```

```json
{
  "schemaVersion": "1.0.0",
  "activeProfiles": {
    "discovery_reasoning": {
      "provider": "gemini",
      "model": "gemini-3.1-pro"
    },
    "hard_reasoning": {
      "provider": "deepseek",
      "model": "deepseek-v4-pro"
    }
  }
}
```

## 6. Roles auth

File:

```txt
roles.auth.json
```

```json
{
  "schemaVersion": "1.0.0",
  "roles": [
    {
      "roleId": "admin",
      "displayName": "Admin",
      "homePath": "/dashboard",
      "storageStatePath": "generated-tests/playwright/.auth/admin.json",
      "enabled": true
    }
  ]
}
```

## 7. Exploration policy

File:

```txt
exploration.policy.json
```

```json
{
  "schemaVersion": "1.0.0",
  "safeMode": true,
  "maxDepth": 4,
  "maxActionsPerPage": 30,
  "maxVisitsPerState": 2,
  "seedPaths": ["/dashboard"],
  "blockedTextPatterns": ["delete", "remove", "logout", "publish", "approve"]
}
```

## 8. Exploration events

File:

```txt
exploration.events.jsonl
```

Each line:

```json
{
  "timestamp": "2026-04-30T12:00:00Z",
  "roleId": "admin",
  "fromStateId": "STATE-DASHBOARD",
  "actionType": "click_non_destructive",
  "targetLabel": "Tasks",
  "result": "success",
  "toStateId": "STATE-TASKS-LIST"
}
```

## 9. DOM observations

File:

```txt
dom.observations.json
```

```json
{
  "schemaVersion": "1.0.0",
  "observations": [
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
      "tables": [
        {
          "name": "Tasks table",
          "columns": ["Title", "Status", "Owner", "Actions"]
        }
      ],
      "forms": [],
      "modals": []
    }
  ]
}
```

## 10. Navigation tree

File:

```txt
navigation.tree.json
```

```json
{
  "schemaVersion": "1.0.0",
  "root": {
    "name": "Dashboard",
    "route": "/dashboard",
    "children": [
      {
        "name": "Tasks",
        "route": "/tasks",
        "children": [
          {
            "name": "Create Task",
            "route": "/tasks/create"
          }
        ]
      }
    ]
  }
}
```

## 11. Route observations

File:

```txt
route.observations.json
```

```json
{
  "schemaVersion": "1.0.0",
  "routes": [
    {
      "routeId": "ROUTE-TASKS-LIST",
      "route": "/tasks",
      "routeType": "static",
      "discoveredBy": ["side-nav"],
      "rolesSeen": ["admin"]
    },
    {
      "routeId": "ROUTE-TASK-DETAILS",
      "routePattern": "/tasks/:id",
      "routeType": "dynamic",
      "discoveredBy": ["table-row-click"],
      "rolesSeen": ["admin"]
    }
  ]
}
```

## 12. Page catalog

File:

```txt
page.catalog.json
```

```json
{
  "schemaVersion": "1.0.0",
  "pages": [
    {
      "pageId": "PAGE-TASK-LIST",
      "pageName": "TaskListPage",
      "type": "list",
      "primaryRoute": "/tasks",
      "entryPoints": ["side-nav"],
      "keyFeatures": ["data-table", "search", "create-button"],
      "rolesSeen": ["admin"],
      "confidence": 0.92,
      "reviewStatus": "auto_accepted"
    }
  ]
}
```

## 13. Component catalog

File:

```txt
component.catalog.json
```

```json
{
  "schemaVersion": "1.0.0",
  "components": [
    {
      "componentId": "COMP-DATA-TABLE",
      "componentName": "DataTable",
      "componentType": "table",
      "usedInPages": ["PAGE-TASK-LIST"],
      "confidence": 0.88,
      "reviewStatus": "review_optional"
    }
  ]
}
```

## 14. Locator registry

File:

```txt
locator.registry.json
```

```json
{
  "schemaVersion": "1.0.0",
  "locators": [
    {
      "locatorId": "LOC-CREATE-TASK-BUTTON",
      "pageId": "PAGE-TASK-LIST",
      "elementName": "createTaskButton",
      "preferred": "page.getByRole('button', { name: 'Create Task' })",
      "fallbacks": [],
      "strategy": "role",
      "confidence": 0.95,
      "riskFlags": [],
      "reviewStatus": "auto_accepted"
    }
  ]
}
```

## 15. Locator review queue

File:

```txt
locator.review.queue.json
```

```json
{
  "schemaVersion": "1.0.0",
  "items": [
    {
      "locatorId": "LOC-LOW-CONFIDENCE-001",
      "reason": "position_based_selector",
      "confidence": 0.42,
      "suggestedAction": "Use Codegen Pick Locator or add data-testid"
    }
  ]
}
```

## 16. Codegen actions

File:

```txt
codegen.actions.json
```

```json
{
  "schemaVersion": "1.0.0",
  "source": "codegen.raw.spec.ts",
  "actions": [
    {
      "order": 1,
      "type": "click",
      "locator": "page.getByRole('button', { name: 'Create Task' })",
      "semanticName": "createTaskButton"
    }
  ]
}
```

## 17. Generation plan

File:

```txt
generation.plan.json
```

```json
{
  "schemaVersion": "1.0.0",
  "planId": "GEN-001",
  "sourceArtifacts": [
    "page.catalog.json",
    "component.catalog.json",
    "locator.registry.json"
  ],
  "filesToCreate": [
    {
      "type": "page",
      "path": "generated-tests/src/pages/TaskListPage.ts",
      "sourcePageId": "PAGE-TASK-LIST"
    }
  ],
  "filesToUpdate": []
}
```

## 18. Test request later

File:

```txt
test.request.json
```

```json
{
  "schemaVersion": "1.0.0",
  "requestId": "REQ-001",
  "sourceLanguage": "ar",
  "originalText": "ضيف تيست لإنشاء تاسك والتأكد إن رسالة النجاح ظهرت",
  "normalizedEnglishIntent": "Add a test to create a task and verify that the success message appears."
}
```

## 19. Scenario normalized later

File:

```txt
scenario.normalized.json
```

```json
{
  "schemaVersion": "1.0.0",
  "scenarioId": "SC-TASK-CREATE-001",
  "title": "Create task and verify success message",
  "role": "admin",
  "businessArea": "tasks",
  "steps": [
    {
      "action": "navigate",
      "target": "TaskListPage"
    },
    {
      "action": "create_entity",
      "entity": "task"
    },
    {
      "action": "assert_success_message",
      "value": "created"
    }
  ],
  "expectedResults": ["Success message appears"]
}
```

## 20. Validation report

File:

```txt
validation.report.json
```

```json
{
  "schemaVersion": "1.0.0",
  "status": "warning",
  "checks": [
    {
      "name": "low_confidence_locators",
      "status": "warning",
      "count": 2
    },
    {
      "name": "typescript_compile",
      "status": "pass"
    }
  ]
}
```

## 21. Review status values

Use these values:

```txt
auto_accepted
review_optional
needs_review
blocked
manual_override
approved
rejected
```

## 22. Confidence thresholds

```txt
>= 0.90  auto accepted
0.75-0.89 warning/review optional
0.50-0.74 needs review
< 0.50 blocked
```

## 23. Artifact rule

If it matters, write it to an artifact.

No hidden state in the model conversation should become the source of truth.
