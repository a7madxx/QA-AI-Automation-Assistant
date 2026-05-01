# Runtime Discovery

The discovery worker explores a live application safely through Playwright MCP.

## Phases

### Phase 1 — Login

1. Opens the first configured seed URL through Playwright MCP.
2. Captures a raw accessibility snapshot.
3. Detects the first enabled role and reads credentials from env vars.
4. Fills the login form when textboxes are visible.
5. Clicks the detected login button only after safety classification.
6. Captures a post-login snapshot and checks if login succeeded.

### Phase 2 — Deep Navigation

After login, the `DeepNavigator` takes over:

1. Captures a snapshot of the current page.
2. Computes a **state identity key** from `route + headings + role + active tab + modal` to track unique pages.
3. Extracts all navigable elements from the snapshot in priority order:
   - Links → Menu items → Tabs → Tree items → Buttons
4. For each element, the **safe action classifier** decides: `allowed`, `blocked`, or `requires_confirmation`.
5. If allowed, clicks the element, waits for navigation, captures the new page.
6. If the new page has a different state key, registers it and **recurses** (depth-first).
7. After exploring, navigates back to the parent page.
8. Respects budgets:
   - `maxDepth` — maximum navigation depth
   - `maxActionsPerPage` — max elements to click on one page
   - `maxVisitsPerState` — max revisits before skipping a state
   - Total action budget = `maxActionsPerPage × maxDepth`
   - Total state budget = 80 unique pages
9. Visits additional seed paths after the initial exploration tree is done.

### Phase 3 — Write Artifacts

All captured data is persisted as structured artifacts.

## State Identity

A state is not identified by URL alone. The state key combines:

```
route (without language prefix) + first 3 headings + role ID + active tab + modal
```

This prevents treating `/ar/tasks` and `/en/tasks` as different pages, and distinguishes pages that share a URL but show different content.

## Safety

The safe action classifier blocks destructive actions by default:

- `delete`, `remove`, `logout`, `publish`, `approve`, `disable`, `revoke`

ASAS LMS has a conditional rule that allows `delete` only when the context contains `inactive`.

Unknown actions are **not** clicked in safe mode.

## Artifacts

```txt
artifacts/discovery/exploration.policy.json     — input policy snapshot
artifacts/discovery/exploration.events.jsonl     — every action taken
artifacts/discovery/snapshot.index.json          — index of captured snapshots
artifacts/discovery/dom.observations.json        — structured observations per page
artifacts/discovery/discovery.progress.json      — summary progress data
artifacts/discovery/exploration.summary.json     — deep nav stats and warnings
artifacts/discovery/snapshots/*.snapshot.md       — raw MCP snapshots per state
artifacts/config/project.config.snapshot.json     — project config at run time
artifacts/config/roles.auth.snapshot.json         — roles config at run time
```

## Architecture

```txt
RuntimeDiscoveryWorker
  ├── Phase 1: Login (direct MCP calls)
  ├── Phase 2: DeepNavigator
  │     ├── StateTracker (loop detection, budgets)
  │     ├── SafeActionClassifier (safety gates)
  │     └── SnapshotParser (element extraction)
  └── Phase 3: Artifact writing
```

## Key modules

| Module | Path | Purpose |
|---|---|---|
| `runtime_discovery.py` | `workers/` | Worker entry point, login, artifact writing |
| `navigator.py` | `discovery/` | Deep crawling engine |
| `state_tracker.py` | `discovery/` | State identity, loop detection, budgets |
| `safe_action_classifier.py` | `discovery/` | Action safety classification |
| `snapshot_parser.py` | `discovery/` | Parse MCP snapshots into structured data |
