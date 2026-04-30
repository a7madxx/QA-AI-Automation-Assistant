# 08 — Playwright Codegen Helper

Playwright Codegen can help the system, but it should not be the core generator.

## 1. Correct role of Codegen

Use Codegen as a helper for:

- manual flow recording
- locator harvesting
- assertion examples
- auth storage state creation
- low-confidence locator review

Do not use Codegen as the final framework architecture.

## 2. Why not use Codegen as the final generator

Raw Codegen output is usually procedural.

Example style:

```ts
await page.getByRole('link', { name: 'Tasks' }).click();
await page.getByRole('button', { name: 'Create Task' }).click();
await page.getByLabel('Title').fill('My task');
await page.getByRole('button', { name: 'Save' }).click();
```

Our final framework should be higher level:

```ts
await app.tasks.createTask({ title: taskTitle });
await app.tasks.expectTaskVisible(taskTitle);
```

So Codegen output should be transformed into artifacts, not committed as final architecture.

## 3. Codegen helper stage

Add a stage called:

```txt
Import Codegen Flow
```

Inputs:

```txt
codegen.raw.spec.ts
optional flow name
optional business area
optional role
```

Outputs:

```txt
codegen.actions.json
codegen.locators.json
codegen.assertions.json
flow.seed.json
```

## 4. Codegen raw input example

```ts
import { test, expect } from '@playwright/test';

test('create task', async ({ page }) => {
  await page.goto('https://staging.example.com/tasks');
  await page.getByRole('button', { name: 'Create Task' }).click();
  await page.getByLabel('Title').fill('Task A');
  await page.getByRole('button', { name: 'Save' }).click();
  await expect(page.getByText('Task created')).toBeVisible();
});
```

## 5. Parsed actions output

```json
{
  "schemaVersion": "1.0.0",
  "sourceFile": "codegen.raw.spec.ts",
  "actions": [
    {
      "order": 1,
      "type": "navigate",
      "target": "https://staging.example.com/tasks"
    },
    {
      "order": 2,
      "type": "click",
      "locator": "page.getByRole('button', { name: 'Create Task' })",
      "semanticName": "createTaskButton"
    },
    {
      "order": 3,
      "type": "fill",
      "locator": "page.getByLabel('Title')",
      "value": "Task A",
      "semanticName": "taskTitleInput"
    }
  ]
}
```

## 6. Flow seed output

```json
{
  "schemaVersion": "1.0.0",
  "flowId": "FLOW-TASK-CREATE-SEED",
  "flowName": "CreateTaskFlowSeed",
  "businessArea": "tasks",
  "source": "playwright-codegen",
  "steps": [
    {
      "action": "open_create_task",
      "page": "TaskListPage",
      "element": "createTaskButton"
    },
    {
      "action": "fill_task_title",
      "page": "CreateTaskPage",
      "element": "taskTitleInput"
    },
    {
      "action": "submit_task",
      "page": "CreateTaskPage",
      "element": "saveButton"
    }
  ],
  "assertions": [
    {
      "type": "visible_text",
      "value": "Task created"
    }
  ]
}
```

## 7. Locator merge behavior

When Codegen locators are imported:

1. compare them against existing `locator.registry.json`
2. if matching element exists, add as evidence/fallback
3. if locator is better than current preferred locator, mark as suggested override
4. never silently replace approved locators
5. add conflicts to review queue

## 8. Use Codegen for auth setup

Codegen can help record login and save authenticated browser state.

Target files:

```txt
generated-tests/playwright/.auth/admin.json
generated-tests/playwright/.auth/user.json
```

The platform should provide a GUI action:

```txt
Record login session for role
```

This opens/starts Codegen flow and saves storage state.

## 9. GUI workflow

```txt
Open Codegen Helper
→ choose business area
→ paste/upload codegen raw spec
→ parse actions
→ preview extracted locators
→ approve flow seed
→ merge locator suggestions
```

## 10. Bad Codegen imports

The parser should warn if:

- no assertions exist
- too many positional selectors
- XPath is used heavily
- locator names are unclear
- destructive actions are present
- the flow includes logout/delete/publish

## 11. Final rule

Codegen is a **manual evidence collector**.

The platform still owns:

- artifact normalization
- locator registry
- design-pattern generation
- validation gates
