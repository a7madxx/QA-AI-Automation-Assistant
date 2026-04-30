# 11 — Generated TypeScript Playwright Framework

The Python platform generates and maintains a TypeScript Playwright framework.

## 1. Framework goal

Generated tests should be readable and maintainable.

Bad generated test:

```ts
await page.getByRole('button', { name: 'Create Task' }).click();
await page.getByLabel('Title').fill('Task A');
await page.getByRole('button', { name: 'Save' }).click();
await expect(page.getByText('Created')).toBeVisible();
```

Better generated test:

```ts
test('Admin can create a task', async ({ app }) => {
  const task = testData.tasks.validTask();

  await app.tasks.createTask(task);
  await app.tasks.expectTaskVisible(task.title);
});
```

## 2. Required structure

```txt
generated-tests/
  package.json
  playwright.config.ts
  tsconfig.json

  playwright/
    .auth/
      admin.json
      user.json

  src/
    pages/
    components/
    flows/
    assertions/
    fixtures/
    registry/

  tests/
    generated/
    smoke/
    regression/
    review-required/

  test-data/
  reports/
  traces/
  screenshots/
```

## 3. Page objects

Page objects represent pages or page-level areas.

Example:

```ts
import { Page } from '@playwright/test';

export class TaskListPage {
  constructor(private readonly page: Page) {}

  readonly createTaskButton = this.page.getByRole('button', { name: 'Create Task' });
  readonly searchInput = this.page.getByPlaceholder('Search');

  async goto() {
    await this.page.goto('/tasks');
  }

  async openCreateTask() {
    await this.createTaskButton.click();
  }
}
```

Page objects should contain:

- page navigation
- page-specific elements
- simple page actions

Page objects should not contain:

- full business workflows
- cross-page journeys
- test assertions unrelated to page state

## 4. Components

Components represent reusable UI widgets.

Example:

```ts
import { Page } from '@playwright/test';

export class DataTable {
  constructor(private readonly page: Page) {}

  rowByText(text: string) {
    return this.page.getByRole('row').filter({ hasText: text });
  }

  async openRowByText(text: string) {
    await this.rowByText(text).click();
  }
}
```

Common generated components:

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
ConfirmationDialog
```

## 5. Flows

Flows represent business actions.

Example:

```ts
import { TaskListPage } from '../pages/TaskListPage';
import { CreateTaskPage } from '../pages/CreateTaskPage';

export class TaskFlow {
  constructor(
    private readonly taskListPage: TaskListPage,
    private readonly createTaskPage: CreateTaskPage
  ) {}

  async createTask(task: { title: string; description?: string }) {
    await this.taskListPage.goto();
    await this.taskListPage.openCreateTask();
    await this.createTaskPage.fillTask(task);
    await this.createTaskPage.submit();
  }
}
```

Flows should contain:

- cross-page business actions
- reusable journeys
- intent-level operations

Flows should not contain:

- raw locator definitions
- one-off assertions
- test data generation

## 6. Assertions

Assertions are centralized.

Example:

```ts
import { expect, Page } from '@playwright/test';

export class ToastAssertions {
  constructor(private readonly page: Page) {}

  async expectSuccessMessage(message: RegExp | string) {
    await expect(this.page.getByRole('status')).toContainText(message);
  }
}
```

## 7. Fixtures

Fixtures assemble pages, flows, and assertions.

Example:

```ts
import { test as base } from '@playwright/test';
import { TaskListPage } from '../pages/TaskListPage';
import { CreateTaskPage } from '../pages/CreateTaskPage';
import { TaskFlow } from '../flows/TaskFlow';
import { ToastAssertions } from '../assertions/ToastAssertions';

export const test = base.extend<{
  app: {
    tasks: TaskFlow;
    toast: ToastAssertions;
  };
}>({
  app: async ({ page }, use) => {
    const taskListPage = new TaskListPage(page);
    const createTaskPage = new CreateTaskPage(page);

    await use({
      tasks: new TaskFlow(taskListPage, createTaskPage),
      toast: new ToastAssertions(page)
    });
  }
});
```

## 8. Registry files

Registry files are generated from artifacts.

### `routes.ts`

```ts
export const routes = {
  dashboard: '/dashboard',
  tasks: '/tasks',
  createTask: '/tasks/create'
} as const;
```

### `pages.ts`

```ts
export const pages = {
  taskList: 'TaskListPage',
  createTask: 'CreateTaskPage'
} as const;
```

### `locators.ts`

Optional metadata mirror of locator registry.

## 9. Test files

Generated tests should be short.

Example:

```ts
import { test } from '../../src/fixtures/appFixture';

const taskTitle = `Auto Task ${Date.now()}`;

test('Admin can create a task and see it in the task list', async ({ app }) => {
  await app.tasks.createTask({ title: taskTitle });
  await app.tasks.expectTaskVisible(taskTitle);
});
```

## 10. Naming rules

### Pages

```txt
TaskListPage
CreateTaskPage
UserDetailsPage
SettingsPage
```

### Components

```txt
DataTable
FilterPanel
Toast
Modal
SideNav
```

### Flows

```txt
TaskFlow
AuthFlow
UserManagementFlow
```

### Assertions

```txt
ToastAssertions
PageAssertions
TaskAssertions
```

### Specs

```txt
task-create.spec.ts
auth-login-valid.spec.ts
user-edit-profile.spec.ts
```

## 11. Generation rules

- Only write files listed in `generation.plan.json`.
- Do not overwrite manually modified files without backup or diff.
- Separate generated and manually approved files if needed.
- Add a generated header comment to generated files.
- Keep imports clean.
- Run TypeScript validation after generation.

## 12. Generated file header

```ts
// Auto-generated by QA AI Platform.
// Source artifacts: page.catalog.json, locator.registry.json
// Manual edits may be overwritten unless protected.
```

## 13. Protected manual code

For future versions, support protected zones:

```ts
// <manual-code>
// user custom code here
// </manual-code>
```

The generator should preserve these zones.

## 14. Validation after generation

Run:

```bash
npm run typecheck
npx playwright test --list
```

Optional later:

```bash
npx playwright test tests/generated/some-test.spec.ts
```

## 15. Final rule

Generated TypeScript should reflect design patterns, not raw browser actions.
