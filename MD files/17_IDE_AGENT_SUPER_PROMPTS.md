# 17 — IDE Agent Super Prompts

Use these prompts with Codex or your IDE AI agent.

## Prompt 1 — Start implementation from blueprint

```text
You are implementing a Python-based QA AI Automation Platform from the Markdown blueprint files in this repository.

Read the files in this order:
1. 00_START_HERE.md
2. 01_FULL_IDEA_OVERVIEW.md
3. 02_FINAL_ARCHITECTURE_DECISIONS.md
4. 03_VERSION_ROADMAP.md
5. 04_REPOSITORY_STRUCTURE.md
6. 05_GUI_AND_STAGE_REGISTRY.md
7. 06_MODEL_PROVIDER_ROUTER.md
8. 07_PLAYWRIGHT_MCP_DISCOVERY.md
9. 08_PLAYWRIGHT_CODEGEN_HELPER.md
10. 09_ARTIFACTS_AND_SCHEMAS.md
11. 10_PIPELINE_STAGES_DETAILED.md
12. 11_GENERATED_TYPESCRIPT_FRAMEWORK.md
13. 12_ENGLISH_ARABIC_TEST_GENERATION.md
14. 13_VALIDATION_AND_REVIEW_GATES.md
15. 14_PYTHON_BACKEND_DESIGN.md
16. 15_API_AND_GUI_ENDPOINTS.md
17. 16_IMPLEMENTATION_PLAN_BY_VERSION.md
18. 18_DEFINITION_OF_DONE_CHECKLISTS.md

Important architecture decisions:
- Python is the backend/orchestrator.
- GUI is part of v1.
- TypeScript Playwright is generated output.
- Start with GUI + stage registry + discovery/app-map, not English/Arabic test generation.
- Playwright MCP is the browser discovery tool layer, not the whole brain.
- Playwright Codegen is a helper/manual-seeding tool, not the final generator.
- AI providers must be swappable.
- Start with API-key models, especially Gemini 3.1 Pro profile.
- Local Ollama comes later and should use only two models initially.
- All important state must be saved as artifacts.

First implementation target:
Build Version 0.1 and 0.2 foundation.

Implement:
1. backend FastAPI app
2. stage definition schemas
3. static stage registry
4. run context and artifact store
5. fake worker execution
6. basic run folder creation
7. `/api/stages`
8. `/api/stages/{stage_id}/run`
9. frontend React shell or placeholder if frontend setup is not yet possible
10. dashboard showing stages from backend

Do not implement Playwright MCP yet.
Do not implement test generation yet.
Do not redesign the architecture.

Before coding:
- summarize your understanding
- list files you will create
- implement in small commits/steps
- after implementation, report what works and what remains stubbed
```

## Prompt 2 — Implement model provider registry

```text
Continue the QA AI Automation Platform implementation.

Read:
- 06_MODEL_PROVIDER_ROUTER.md
- 14_PYTHON_BACKEND_DESIGN.md
- 15_API_AND_GUI_ENDPOINTS.md
- 16_IMPLEMENTATION_PLAN_BY_VERSION.md

Implement Version 0.3: Model Provider Registry.

Requirements:
1. Add AIProvider base interface.
2. Add ModelProfile Pydantic schema.
3. Add ModelRouter.
4. Add FakeProvider.
5. Add GeminiProvider skeleton using environment variable for API key.
6. Add provider test endpoint.
7. Add model config endpoint.
8. Add model call logging to `model.calls.jsonl`.
9. Add frontend model configuration page or minimal UI.

Do not hardcode Gemini in workers.
Workers must request profiles like `discovery_reasoning`.
```

## Prompt 3 — Implement Playwright MCP connection

```text
Continue the QA AI Automation Platform implementation.

Read:
- 07_PLAYWRIGHT_MCP_DISCOVERY.md
- 10_PIPELINE_STAGES_DETAILED.md
- 15_API_AND_GUI_ENDPOINTS.md

Implement Version 0.4: Playwright MCP connection.

Requirements:
1. Create MCP client abstraction.
2. Create PlaywrightMCPClient skeleton.
3. Add MCP config schema.
4. Add `/api/mcp/status`.
5. Add `/api/mcp/test`.
6. Add stage `connect-playwright-mcp`.
7. Store test result artifact.
8. Show MCP status in GUI.

Do not implement full discovery yet.
Focus only on connection and health check.
```

## Prompt 4 — Implement runtime discovery MVP

```text
Continue the QA AI Automation Platform implementation.

Read:
- 07_PLAYWRIGHT_MCP_DISCOVERY.md
- 09_ARTIFACTS_AND_SCHEMAS.md
- 10_PIPELINE_STAGES_DETAILED.md
- 13_VALIDATION_AND_REVIEW_GATES.md

Implement Version 0.5: Runtime Discovery MVP.

Requirements:
1. Add exploration policy schema.
2. Add role/session schema.
3. Add safe action classifier.
4. Add discovery worker.
5. Integrate with Playwright MCP client.
6. Log events to `exploration.events.jsonl`.
7. Save observations to `dom.observations.json`.
8. Show discovery progress in GUI.
9. Enforce safe mode.
10. Enforce max depth and action limits.

Do not generate tests.
Do not generate final framework yet.
```

## Prompt 5 — Implement app-map and locator registry

```text
Continue the QA AI Automation Platform implementation.

Read:
- 09_ARTIFACTS_AND_SCHEMAS.md
- 10_PIPELINE_STAGES_DETAILED.md
- 13_VALIDATION_AND_REVIEW_GATES.md

Implement Versions 0.6 and 0.7.

Requirements:
1. Build navigation tree from discovery events.
2. Build route observations.
3. Build role access map.
4. Build page catalog.
5. Build component catalog.
6. Build locator registry.
7. Create locator review queue.
8. Add artifact viewer in GUI.
9. Add locator review table.

Use deterministic logic first.
Use model reasoning only where semantic naming/classification is needed.
```

## Prompt 6 — Implement Codegen helper

```text
Continue implementation.

Read:
- 08_PLAYWRIGHT_CODEGEN_HELPER.md
- 09_ARTIFACTS_AND_SCHEMAS.md

Implement Version 0.8.

Requirements:
1. Add Codegen import UI/API.
2. Accept raw Codegen spec text or file.
3. Parse actions and locators.
4. Create `codegen.actions.json`.
5. Create `codegen.locators.json`.
6. Create `flow.seed.json`.
7. Add locator merge suggestions to review queue.
8. Do not replace approved locators silently.
```

## Prompt 7 — Implement TypeScript framework generation

```text
Continue implementation.

Read:
- 11_GENERATED_TYPESCRIPT_FRAMEWORK.md
- 13_VALIDATION_AND_REVIEW_GATES.md
- 16_IMPLEMENTATION_PLAN_BY_VERSION.md

Implement Version 0.9.

Requirements:
1. Generate base Playwright TypeScript project.
2. Generate page objects from page catalog and locator registry.
3. Generate components from component catalog.
4. Generate flows from flow seeds or app-map artifacts.
5. Generate assertion helpers.
6. Generate fixtures and registries.
7. Create `generation.plan.json` before writing files.
8. Run TypeScript validation.

Do not generate tests from English/Arabic yet.
```

## Prompt 8 — Implement English/Arabic test generation later

```text
Continue implementation after discovery and framework generation work.

Read:
- 12_ENGLISH_ARABIC_TEST_GENERATION.md
- 09_ARTIFACTS_AND_SCHEMAS.md
- 11_GENERATED_TYPESCRIPT_FRAMEWORK.md

Implement Version 1.1 to 1.3.

Requirements:
1. Add English/Arabic request input.
2. Detect language.
3. Preserve original text.
4. Create normalized English intent.
5. Create scenario artifact.
6. Map scenario to discovered app artifacts.
7. Create generation plan.
8. Generate TypeScript spec in correct folder.
9. Use existing flows/assertions if possible.
10. Validate generated code.
```
