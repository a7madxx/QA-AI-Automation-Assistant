# 12 — English and Arabic Test Generation

This feature comes after app discovery and framework generation.

It should not be the first milestone.

## 1. Why it comes later

A request like:

```txt
Add a test for creating a task
```

or:

```txt
ضيف تيست لإنشاء تاسك
```

needs existing artifacts:

- page catalog
- component catalog
- locator registry
- role access map
- generated framework files

Without those, the system will guess too much.

## 2. Final goal

The user can write either English or Arabic:

```bash
qa-ai add-test "Add a test that creates a task and verifies the success message"
```

or:

```bash
qa-ai add-test "ضيف تيست لإنشاء تاسك والتأكد إن رسالة النجاح ظهرت"
```

The system will:

1. detect language
2. normalize the request
3. create a structured scenario
4. map scenario to existing app artifacts
5. create generation plan
6. generate/update TypeScript files
7. validate output
8. show result in GUI

## 3. Request artifact

File:

```txt
test.request.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "requestId": "REQ-001",
  "sourceLanguage": "ar",
  "originalText": "ضيف تيست لإنشاء تاسك والتأكد إن رسالة النجاح ظهرت",
  "normalizedEnglishIntent": "Add a test to create a task and verify that the success message appears.",
  "createdAt": "2026-04-30T12:00:00Z"
}
```

## 4. Scenario artifact

File:

```txt
scenario.normalized.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "scenarioId": "SC-TASK-CREATE-001",
  "title": "Create task and verify success message",
  "sourceRequestId": "REQ-001",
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
  "expectedResults": [
    "Task is created",
    "Success message appears"
  ],
  "unknowns": [],
  "confidence": 0.86
}
```

## 5. Arabic handling

Arabic should be first-class input.

Pipeline:

```txt
Arabic input
→ detect language
→ normalize Arabic wording if needed
→ create normalized English intent
→ preserve original Arabic
→ generate English TypeScript names
```

Generated class/test names should be English.

Reason:

- TypeScript identifiers are easier to maintain in English
- conventions are more standard
- generated code stays readable for tools and teams

## 6. Examples

### Arabic input

```txt
ضيف تيست يتأكد إن الأدمن يقدر يضيف مستخدم جديد
```

Normalized English intent:

```txt
Add a test that verifies an admin can create a new user.
```

Generated scenario title:

```txt
Admin can create a new user
```

Generated file:

```txt
tests/generated/user-create.spec.ts
```

## 7. Scenario mapping

The scenario must be mapped to existing artifacts.

Inputs:

```txt
scenario.normalized.json
page.catalog.json
component.catalog.json
locator.registry.json
role.access.map.json
```

Output:

```txt
scenario.mapping.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "scenarioId": "SC-TASK-CREATE-001",
  "matchedPages": ["PAGE-TASK-LIST", "PAGE-TASK-CREATE"],
  "matchedComponents": ["COMP-TOAST"],
  "requiredRole": "admin",
  "coverageStatus": "mapped",
  "confidence": 0.89,
  "gaps": []
}
```

## 8. Generation plan

The system should not write files randomly.

It must create:

```txt
generation.plan.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "scenarioId": "SC-TASK-CREATE-001",
  "filesToCreate": [
    {
      "type": "spec",
      "path": "generated-tests/tests/generated/task-create.spec.ts"
    }
  ],
  "filesToUpdate": [
    {
      "type": "flow",
      "path": "generated-tests/src/flows/TaskFlow.ts"
    },
    {
      "type": "assertion",
      "path": "generated-tests/src/assertions/TaskAssertions.ts"
    }
  ]
}
```

## 9. Blockers

The system must block generation if:

- required page is not discovered
- required locator is low confidence
- required role cannot access page
- expected result has no observable assertion
- scenario is too vague
- mapping confidence is too low

## 10. GUI test request flow

```txt
Open Test Requests page
→ enter English/Arabic request
→ preview normalized scenario
→ review missing info
→ run mapping
→ preview generation plan
→ approve generation
→ validate generated files
```

## 11. Good generated test style

```ts
import { test } from '../../src/fixtures/appFixture';

test('Admin can create a task and verify success message', async ({ app }) => {
  const task = app.testData.tasks.validTask();

  await app.tasks.createTask(task);
  await app.toast.expectSuccessMessage(/created/i);
});
```

## 12. Bad generated test style

```ts
await page.getByRole('button', { name: 'Create Task' }).click();
await page.getByLabel('Title').fill('Task');
await page.getByRole('button', { name: 'Save' }).click();
await expect(page.getByText('Created')).toBeVisible();
```

This is too low-level for the final design.

## 13. Final rule

Natural language test generation is a high-level feature built on top of discovery artifacts.

It should not bypass the app-map, locator registry, or generation plan.
