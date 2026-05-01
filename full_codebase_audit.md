# QA AI Platform — Full Codebase Audit Report

> **Audit Date:** 2026-05-01  
> **Scope:** All 19 blueprint docs (MD files) + every implementation file (backend, frontend, config, docs)  
> **Verdict:** The codebase is architecturally solid and faithfully follows the blueprint. The issues found below are refinements, not show-stoppers.

---

## 1. Executive Summary

| Dimension | Rating | Notes |
|-----------|--------|-------|
| Blueprint ↔ Code alignment | ✅ Strong | Stage definitions, artifact paths, schemas all match docs |
| Architecture integrity | ✅ Strong | Clean separation: workers, providers, schemas, core |
| Discovery pipeline | ✅ Strong | Login → deep nav → artifact writing works end-to-end |
| Safety system | ✅ Strong | Classifier correctly blocks destructive actions with Arabic support |
| API surface | ⚠️ Good | Functional but has some gaps vs blueprint spec |
| Frontend | ⚠️ Good | Functional shell, but needs routing and some pages |
| Error handling | ⚠️ Good | Present but some edge cases exist |
| Testing | ⚠️ Needs work | Only discovery tests exist; no API/integration tests |
| Security | ⚠️ Needs attention | Some path traversal and CORS hardening needed |

---

## 2. Bugs & Code Issues

### 🔴 P0 — Potential Bugs

#### 2.1 Race condition in `generate_run_id`
**File:** [ids.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/core/ids.py#L15-L24)

```python
def generate_run_id(runs_dir: Path) -> str:
    existing = [
        path.name
        for path in runs_dir.rglob(f"{prefix}*")
        if path.is_dir() and path.name[len(prefix):].isdigit()
    ]
    next_index = len(existing) + 1
```

**Problem:** If two runs start concurrently, `rglob` may return the same count for both, producing **duplicate run IDs**. The directory may not exist yet when the second `rglob` runs.

**Fix:** Use `uuid4()` or add a lock/retry mechanism. Alternatively, use `itertools.count` or atomic file creation.

---

#### 2.2 `run_with_session` timeout applies to entire discovery
**File:** [playwright_mcp_client.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/providers/mcp/playwright_mcp_client.py#L96)

```python
async with asyncio.timeout(self.config.timeoutMs / 1000):
```

The `timeoutMs` from `mcp.json` is 45 seconds. Discovery can take **minutes** for deep navigation across many pages. This will kill long discovery runs mid-execution.

**Fix:** Use a separate `discoveryTimeoutMs` config or multiply the timeout for discovery runs.

---

#### 2.3 `_write_run_status` overwrites multi-stage data
**File:** [executor.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/stages/executor.py#L220-L228)

```python
"stages": [
    {
        "stageId": stage_id,
        "status": status.value,
        ...
    }
]
```

Every stage run writes `run.status.json` with a **single-element** `stages` array. If two stages use the same run directory, the second write obliterates the first stage's status. The `_completed_stage_ids` method expects to scan across multiple runs, but within a single run, stage history is lost.

**Fix:** Read existing `run.status.json`, merge the new stage status, then write back.

---

### 🟡 P1 — Logic Issues

#### 2.4 `_normalise_route` strips valid path segments
**File:** [state_tracker.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/discovery/state_tracker.py#L36-L45)

```python
if len(parts) > 1 and len(parts[1]) <= 5 and parts[1].replace("-", "").isalpha():
    path = "/" + "/".join(parts[2:])
```

This strips **any** first path segment ≤5 chars that's alphabetic. A path like `/admin/dashboard` would lose the `/admin` prefix because `"admin"` is 5 chars and alphabetic. This would merge `/admin/dashboard` with `/user/dashboard`.

**Fix:** Maintain an explicit allowlist of known language codes (`ar`, `en`, `en-US`, `fr`, etc.) instead of the heuristic.

---

#### 2.5 Observation dict access without Pydantic validation
**File:** [runtime_discovery.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/workers/runtime_discovery.py#L420)

```python
latest_summary = all_observations[-1]["pageTitle"] or all_observations[-1]["url"]
```

`observation_from_snapshot()` returns a raw `dict`, not a `DOMObservation` Pydantic model. If the dict key is missing or `None`, this fails silently. Throughout the worker, observations are accessed as dicts, bypassing the schemas you carefully defined.

**Fix:** Return `DOMObservation` objects from `observation_from_snapshot()` and use `.model_dump()` only when writing to JSON.

---

#### 2.6 `PlatformServices` is a module-level singleton that loads eagerly
**File:** [platform.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/services/platform.py#L213)

```python
services = PlatformServices()
```

This runs at import time. If any config file is malformed or the file system is unavailable, **the entire FastAPI app fails to start** with an unhandled exception.

**Fix:** Use a lazy initialization pattern or FastAPI's dependency injection with `@lru_cache`.

---

#### 2.7 Conditional rule uses `local_text` which concatenates label + context
**File:** [safe_action_classifier.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/discovery/safe_action_classifier.py#L107)

```python
local_text = f"{label_text} {local_context if local_context is not None else context}".lower()
```

If `label_text = "Delete"` and `local_context = "inactive item row"`, then `local_text = "delete inactive item row"`. This works. But if the caller passes **both** `context` and `local_context`, the `context` parameter is silently ignored, which could lead to false allows.

**Fix:** Document that `local_context` takes precedence, or raise an error if both are provided.

---

### 🟢 P2 — Minor Issues

#### 2.8 Missing `__init__.py` in some provider subdirectories
The `providers/storage/` directory has an `__init__.py` but no actual provider code. This is a placeholder but could confuse contributors.

#### 2.9 `cancel_run` endpoint is a no-op
**File:** [routes_runs.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/api/routes_runs.py#L35-L41)

Returns hardcoded "not_supported". This should at minimum be documented in the API docs as a planned feature.

#### 2.10 Frontend `App.tsx` uses manual page switching instead of a router
**File:** [App.tsx](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/frontend/src/App.tsx)

The ternary chain doesn't scale. As pages grow (Artifacts, Generation, Runs, Settings — all defined in `PlatformPage`), this becomes hard to maintain.

**Fix:** Use a page map object or install `react-router-dom`.

---

## 3. Blueprint ↔ Code Alignment Gaps

### 3.1 API Endpoints — Missing from Blueprint 15

| Blueprint Endpoint | Implemented? | Notes |
|---|---|---|
| `GET /api/stages` | ✅ | |
| `GET /api/stages/{id}` | ✅ | |
| `POST /api/stages/{id}/run` | ✅ | |
| `GET /api/runs` | ✅ | |
| `GET /api/runs/{id}` | ✅ | |
| `GET /api/runs/{id}/logs` | ✅ | |
| `POST /api/runs/{id}/cancel` | ⚠️ | Stub only |
| `GET /api/artifacts?runId=` | ✅ | |
| `GET /api/artifacts/{runId}/{path}` | ✅ | |
| `GET /api/models/config` | ✅ | |
| `PUT /api/models/config` | ✅ | |
| `POST /api/models/providers/{id}/test` | ✅ | |
| `GET /api/mcp/status` | ✅ | |
| `GET /api/mcp/config` | ✅ | |
| `PUT /api/mcp/config` | ✅ | |
| `POST /api/mcp/test` | ✅ | |
| `GET /api/systems` | ✅ | |
| `GET /api/systems/active` | ✅ | |
| `PUT /api/systems` | ❌ | Blueprint implies system config is editable via API; not implemented |
| `PUT /api/systems/active` | ❌ | Cannot switch active system through API |
| `GET /api/discovery/runs/{id}/progress` | ✅ | |
| `GET /api/health` | ✅ | |

### 3.2 Stage Count Mismatch

- **Blueprint (doc 10):** Defines **20 pipeline stages**
- **Code:** Defines **19 stage definitions** in `definitions.py`
- **Missing stage:** `configure-project` is implemented, but the blueprint mentions a `"seed-codegen-evidence"` stage separate from `"import-codegen-flow"`. The current code merges these.

### 3.3 Artifact Schema Discrepancies

The blueprint (`09_ARTIFACTS_AND_SCHEMAS.md`) defines artifact schemas with specific required fields. The actual Pydantic schemas in `schemas/discovery.py` are close but:

- `DOMObservation.forms` uses `list[dict[str, object]]` instead of a proper nested Pydantic model
- `DOMObservation.tables` uses `list[dict[str, object]]` — same issue
- Blueprint requires `capturedAt` on snapshots; the code uses `generatedAt` on the index only

### 3.4 Version Roadmap Position

- **Blueprint says v0.2** should have the "GUI shell" — ✅ Implemented
- **Blueprint says v0.3** should have "Stage executor + fake workers" — ✅ Implemented 
- **Blueprint says v1.0** should have "Runtime discovery MVP" — ✅ Implemented (deep nav too)
- **Current state is between v1.0 and v1.1** — Discovery works, but app-map/component/locator builders are still fake workers

---

## 4. Architecture Strengths

These aspects are well-executed and should be preserved:

1. **Artifact-first design** — Every stage writes structured JSON artifacts. The `ArtifactStore` with path-escape validation is solid.

2. **Capability routing** — `ModelRouter.generate_json(profile_id, ...)` correctly abstracts provider details. Workers never hardcode model names.

3. **Safety classifier** — Blocks destructive actions with Arabic support, conditional rules, and a clear decision enum. The word-boundary regex for ASCII patterns is clever.

4. **State identity** — `compute_state_key()` using route + headings + role + tab + modal is a smart way to distinguish UI states that share a URL.

5. **Clean provider abstraction** — `AIProvider` base class with `GeminiProvider` and `FakeProvider` is easy to extend for Kimi/DeepSeek/GLM/Ollama.

6. **Path traversal protection** — `ArtifactStore._resolve()` and `StageExecutor._run_root_for_request()` both validate against directory escape. `get_artifact()` also checks.

7. **Credential handling** — Secrets are environment variables only. The `redact_snapshot_text()` function scrubs credentials from stored snapshots.

---

## 5. Security Concerns

### 5.1 CORS is wildcard for methods and headers
**File:** [main.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/main.py#L19-L25)

```python
allow_methods=["*"],
allow_headers=["*"],
```

While origins are restricted, wildcard methods/headers is unnecessarily broad. Consider limiting to `["GET", "POST", "PUT", "OPTIONS"]` and specific headers.

### 5.2 Snapshot text stored with `[:4000]` truncation
**File:** [runtime_discovery.py](file:///d:/Vibe%20Coding/qa-ai-platform-blueprint/backend/app/workers/runtime_discovery.py#L613)

The `summary` field truncates to 4000 chars. If credentials leak through the snapshot before redaction, this stores them. The `redact_snapshot_text` runs first in most paths, but the `_append_snapshot_index` method in the worker receives pre-redacted text, while the navigator does too — this is correct, but worth verifying the call chain.

### 5.3 `.env` file is gitignored ✅
Confirmed in `.gitignore`. Good.

---

## 6. Missing Implementations for Next Sprint

Based on the blueprint roadmap, these are the next priorities:

### 6.1 Immediate (v1.0 completion)
- [ ] **Build App Map Worker** — Convert `dom.observations.json` into `navigation.tree.json`, `page.catalog.json`, `route.observations.json`, `role.access.map.json`
- [ ] **Build Component Catalog Worker** — Detect reusable UI patterns from observations
- [ ] **Build Locator Registry Worker** — Generate ranked locators with confidence scores

### 6.2 Short-term (v1.1)
- [ ] **Review Artifacts UI** — Manual override interface for locators and page classifications
- [ ] **Framework generation plan worker** — Create `generation.plan.json`
- [ ] **TypeScript framework generator** — Actually output page objects, flows, fixtures

### 6.3 Not Started (v2.0+)
- [ ] English/Arabic test request normalization
- [ ] Scenario mapping onto discovered artifacts  
- [ ] Test execution and reporting
- [ ] Drift detection

---

## 7. Recommendations

### High Priority
1. **Fix `generate_run_id` race condition** — Use UUID or atomic creation
2. **Fix discovery timeout** — Separate `discoveryTimeoutMs` or extend timeout for long-running workers
3. **Fix `_normalise_route` path stripping** — Use explicit language code allowlist
4. **Add API/integration tests** — At minimum for stage execution and artifact retrieval routes

### Medium Priority  
5. **Return Pydantic models from `observation_from_snapshot`** — Enforce schema at creation time, not just write time
6. **Lazy-load `PlatformServices`** — Prevent startup crashes from config issues
7. **Implement `PUT /api/systems` and `PUT /api/systems/active`** — Blueprint expects system management through the API
8. **Add frontend routing** — Replace ternary chain with `react-router-dom` or a page map

### Low Priority
9. **Tighten CORS** — Restrict methods and headers
10. **Add structured logging** — The `RunLogger` is good but there's no application-level structured logger for non-run operations
11. **Add `.gitkeep` files** — `generated-tests/` and `examples/` are empty; only `runs/` has keepfile protection
12. **Merge `run.status.json` writes** — Preserve multi-stage history within a run

---

## 8. Files Audited

| Category | Files | Status |
|----------|-------|--------|
| Blueprint docs | 19 MD files | ✅ Reviewed |
| Backend core | 7 files | ✅ Reviewed |
| Backend schemas | 6 files | ✅ Reviewed |
| Backend stages | 3 files | ✅ Reviewed |
| Backend workers | 5 files | ✅ Reviewed |
| Backend providers | 7 files | ✅ Reviewed |
| Backend services | 2 files | ✅ Reviewed |
| Backend discovery | 4 files | ✅ Reviewed |
| Backend API routes | 7 files | ✅ Reviewed |
| Backend tests | 3 files | ✅ Reviewed |
| Frontend core | 3 files | ✅ Reviewed |
| Frontend pages | 3 files | ✅ Reviewed |
| Frontend state | 1 file | ✅ Reviewed |
| Frontend API | 7 files | ✅ Reviewed |
| Frontend types | 6 files | ✅ Reviewed |
| Config files | 4 files | ✅ Reviewed |
| Docs | 3 files | ✅ Reviewed |
| Root files | 5 files | ✅ Reviewed |
| **Total** | **~98 files** | |

---

> **Bottom line:** The codebase is well-architected and faithfully implements the blueprint up to the v1.0 milestone. The P0 bugs (run ID race, discovery timeout, status overwrite) should be fixed before pushing deeper into the pipeline. The foundation is strong — the next priority should be building the app-map/component/locator workers to close out v1.0 properly.
