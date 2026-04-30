# 13 — Validation and Review Gates

Validation is what keeps the platform reliable.

AI can suggest, but validation decides what is accepted.

## 1. Validation principle

Do not trust generated output blindly.

Every important generated artifact or file must pass gates.

## 2. Gate types

### 2.1 Schema gates

Validate every artifact against a Pydantic model or JSON schema.

Examples:

- `page.catalog.json`
- `locator.registry.json`
- `generation.plan.json`
- `scenario.mapping.json`

### 2.2 Confidence gates

Block or review low-confidence outputs.

Recommended thresholds:

```txt
>= 0.90  auto accepted
0.75-0.89 warning / review optional
0.50-0.74 needs review
< 0.50 blocked
```

### 2.3 Safety gates

Block dangerous discovery and generated test actions unless explicitly allowed.

Blocked by default:

- delete
- remove
- logout
- publish
- approve
- revoke
- disable
- permanent submit

### 2.4 Code quality gates

For generated TypeScript:

- TypeScript compile
- Playwright test list
- ESLint later if configured
- duplicate file detection
- import validation
- missing class validation

### 2.5 Architecture gates

Generated code must follow structure:

- pages in `src/pages`
- components in `src/components`
- flows in `src/flows`
- assertions in `src/assertions`
- specs in `tests/generated`

## 3. Locator validation

A locator should be reviewed if:

- confidence < 0.75
- it uses XPath
- it is position-based
- it has multiple matches
- it relies on dynamic ID
- it uses long CSS path
- it is inside a virtualized table
- text is likely dynamic

## 4. Page catalog validation

Validate:

- page names are unique
- routes are unique or intentionally shared
- page type exists in enum
- confidence exists
- role access is recorded
- route links to observations

## 5. Component catalog validation

Validate:

- component names are unique
- component types are known
- used pages exist
- evidence exists
- confidence exists

## 6. Generation plan validation

Validate:

- every file path is inside allowed output root
- no file path escapes project using `../`
- file type is allowed
- referenced page/component IDs exist
- files to update exist or are allowed to be created

## 7. TypeScript framework validation

Commands:

```bash
cd generated-tests
npm run typecheck
npx playwright test --list
```

Later:

```bash
npx playwright test tests/generated/example.spec.ts
```

## 8. Validation report

File:

```txt
validation.report.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "status": "warning",
  "checks": [
    {
      "name": "locator_confidence",
      "status": "warning",
      "message": "2 locators require review",
      "count": 2
    },
    {
      "name": "typescript_compile",
      "status": "pass"
    }
  ],
  "blockingIssues": [],
  "reviewItems": [
    {
      "type": "locator",
      "id": "LOC-LOW-001",
      "reason": "position_based"
    }
  ]
}
```

## 9. Review queues

Review queues should exist for:

- low-confidence locators
- ambiguous pages
- uncertain components
- blocked scenario mappings
- generated file conflicts

## 10. Manual overrides

Manual overrides must always win.

Override files:

```txt
manual.locator.overrides.json
manual.page.aliases.json
manual.route.overrides.json
manual.component.overrides.json
manual.mapping.overrides.json
```

Example:

```json
{
  "schemaVersion": "1.0.0",
  "overrides": [
    {
      "pageId": "PAGE-TASK-LIST",
      "elementName": "createTaskButton",
      "preferredLocator": "page.getByTestId('task-create-button')",
      "reason": "More stable than visible text"
    }
  ]
}
```

## 11. GUI review actions

The GUI should support:

- approve
- reject
- override
- send to Codegen helper
- mark as needs developer `data-testid`
- add note

## 12. Promotion workflow

Generated output should move through statuses:

```txt
generated
→ validated
→ needs_review OR approved
→ promoted
```

Do not treat generated files as final immediately.

## 13. Final rule

The platform should be honest about uncertainty.

If something is not known, mark it as `needs_review` or `blocked` rather than pretending it is correct.
