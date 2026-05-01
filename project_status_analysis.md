# QA AI Platform Blueprint — Status Analysis

## 🏗️ Where Development Stopped

The project is solidly through **Version 0.1–0.5** of the roadmap, with partial work into **0.6**.

---

## ✅ What's Been Built (Completed)

### Version 0.1 — Backend Foundation ✅
| Component | Status | Notes |
|---|---|---|
| FastAPI app (`main.py`) | ✅ Done | 7 routers registered, CORS, health endpoint |
| Pydantic schemas | ✅ Done | `stage`, `run`, `model`, `mcp`, `discovery`, `system` |
| Config loader | ✅ Done | `AppSettings` + `.env` support |
| Artifact store | ✅ Done | `write_json`, `read_json`, `append_jsonl`, `write_text`, `list_files` |
| Stage definitions | ✅ Done | All 19 stages defined with dependencies, inputs, outputs |
| Stage registry | ✅ Done | Dynamic status resolution with dependency tracking |
| Stage executor | ✅ Done | Run dir creation, status writing, worker dispatch |
| Run folder creation | ✅ Done | Full folder hierarchy (12 artifact subdirs) |
| Log writer | ✅ Done | `RunLogger` with JSONL event logging |
| Fake worker | ✅ Done | Generic fake worker for untouched stages |

### Version 0.2 — GUI Shell ✅
| Component | Status | Notes |
|---|---|---|
| React + Vite + TypeScript | ✅ Done | Project scaffolded with React 19 |
| Sidebar + MainLayout | ✅ Done | Dark sidebar with navigation |
| Dashboard page | ✅ Done | Summary strip, stage cards grid, detail panel, log viewer |
| Stage cards | ✅ Done | `StageCard`, `StageDetailPanel` with status badges |
| API integration | ✅ Done | `stagesApi`, `runsApi`, `mcpApi`, `modelsApi`, `systemsApi` |
| System overview panel | ✅ Done | Shows active system, model config, MCP status |
| Log viewer | ✅ Done | Shows events from latest run |
| Error panel | ✅ Done | Global error display |
| CSS design system | ✅ Done | ~585 lines of polished CSS with responsive breakpoints |

### Version 0.3 — Model Provider Registry ✅
| Component | Status | Notes |
|---|---|---|
| AI provider base interface | ✅ Done | `AIProvider` ABC with `generate_json` / `generate_text` |
| Fake provider | ✅ Done | Returns mock responses |
| Gemini provider | ✅ Done | Full implementation with `httpx`, connection test, JSON/text generation |
| Model router | ✅ Done | Profile-based routing, `get_profile`, `get_provider`, `generate_text` |
| Model profiles config | ✅ Done | `gemini-2.5-flash` as `discovery_reasoning` + fake fallback |
| Model API routes | ✅ Done | Config endpoint, provider test endpoint |

### Version 0.4 — Playwright MCP Connection ✅
| Component | Status | Notes |
|---|---|---|
| MCP client interface | ✅ Done | `MCPClient` ABC |
| Playwright MCP client | ✅ Done | Health check, `run_with_session`, stdio transport, env sanitization |
| MCP service | ✅ Done | Config loading, status check, connection test |
| MCP config | ✅ Done | `config/mcp.json` + `config/playwright-mcp.config.json` |
| MCP API routes | ✅ Done | `/api/mcp/status`, `/api/mcp/test` |
| Connect MCP worker | ✅ Done | Real worker that tests MCP connection |

### Version 0.5 — Runtime Discovery MVP ✅
| Component | Status | Notes |
|---|---|---|
| Exploration policy schema | ✅ Done | Safe mode, seeds, blocked patterns, conditional rules |
| Roles/session config | ✅ Done | Env-based credentials, per-system roles |
| Safe action classifier | ✅ Done | Blocked pattern matching + conditional rules |
| Snapshot parser | ✅ Done | `parse_refs`, `parse_url`, `observation_from_snapshot`, credential redaction |
| Discovery worker | ✅ Done | Login flow, snapshot capture, event logging, progress tracking |
| Systems config | ✅ Done | ASAS LMS staging target configured with real discovery policy |
| Discovery API | ✅ Done | Progress endpoint |
| **9 successful discovery runs** | ✅ Executed | Against ASAS LMS staging, latest completed 2026-05-01 |

---

## ⚠️ What's NOT Built Yet (Next Steps)

### Version 0.6 — App-Map Builder ❌ (NEXT)
This is where development should resume. The discovery worker produces raw `dom.observations.json` and `exploration.events.jsonl`, but **no code exists to convert these into structured app-map artifacts**.

Missing components:
| Component | File Path (per blueprint) | Purpose |
|---|---|---|
| State key generator | `backend/app/discovery/state_key.py` | Generate unique state identifiers |
| State graph builder | `backend/app/discovery/state_graph.py` | Build graph from exploration events |
| Navigation tree builder | `backend/app/workers/build_app_map.py` | Create `navigation.tree.json` |
| Route observation builder | (same worker) | Create `route.observations.json` |
| Page classifier | `backend/app/discovery/page_classifier.py` | Classify page types (list, form, dashboard, etc.) |
| Role access map builder | (same worker) | Create `role.access.map.json` |
| Page catalog builder | (same worker) | Create `page.catalog.json` |
| Artifact viewer UI | Frontend pages | GUI to view navigation tree, pages |

### Version 0.7 — Component & Locator Registry ❌
| Component | Purpose |
|---|---|
| Component extractor | Extract reusable UI components from observations |
| Locator candidate generator | Generate ranked locator candidates |
| Locator confidence scoring | Score reliability of each locator |
| Locator review queue | Queue low-confidence locators for human review |
| Locator review GUI | Frontend table for locator review |

### Versions 0.8–1.0+ ❌
- Codegen helper, framework generation, validation, test generation — all future.

---

## 📋 Missing from Blueprint (Cross-cutting gaps)

| Gap | Severity | Notes |
|---|---|---|
| No router in frontend | Medium | `App.tsx` renders only `DashboardPage`; no React Router for Models, MCP, Artifacts pages |
| No dedicated pages beyond Dashboard | Medium | Blueprint calls for 14+ pages; only 1 exists |
| `ModelRouter` not wired into discovery | Low | Discovery worker doesn't use AI reasoning yet; pure MCP-driven |
| No `model.calls.jsonl` logging | Low | Model call audit trail not implemented |
| No `generators/` directory | Low | Expected for v0.9+ |
| No `validators/` directory | Low | Expected for v0.9+ |
| No unit/integration tests | Medium | `backend/app/tests/` directory exists but empty |
| Discovery depth limited | Medium | Current worker only captures login + post-login snapshots; no deep navigation traversal |

---

## 🎯 Recommended Next Action: Build Version 0.6 — App-Map Builder

The highest-value next step is creating the **App-Map Builder** that takes the raw discovery outputs and produces structured artifacts. This involves:

1. **`build_app_map.py` worker** — Read `dom.observations.json` + `exploration.events.jsonl`, produce:
   - `navigation.tree.json`
   - `route.observations.json`
   - `page.catalog.json`
   - `role.access.map.json`

2. **Page classifier** — Classify each observed page (dashboard, list, form, details, etc.)

3. **State graph** — Build a navigation graph from events

4. **Wire the worker** into `StageExecutor._worker_for()` for `build-app-map` stage

5. **Artifact viewer** — Add a basic GUI view for the generated artifacts

> [!IMPORTANT]
> Before building v0.6, the **discovery worker** (v0.5) should also be enhanced to do **deeper navigation** beyond login. Currently it only captures login + post-login snapshots. True multi-page discovery with nav-link clicking is needed to produce useful app-map data.

**Shall I start implementing Version 0.6 (App-Map Builder), or first enhance the discovery worker to navigate deeper into the application?**
