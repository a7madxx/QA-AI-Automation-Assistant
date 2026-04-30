# 00 — Start Here

This blueprint describes the final agreed direction for the QA AI Automation Platform.

The system is a **Python-based orchestration platform with a GUI** that uses AI models and Playwright MCP to discover a live application, build structured app knowledge artifacts, and later generate a TypeScript Playwright automation framework.

## Final core decision

We do **not** start with English/Arabic test generation.

We start with:

```txt
GUI + stage-based orchestrator
→ model provider registry
→ Playwright MCP connection
→ runtime discovery
→ app-map artifacts
→ locator registry
→ artifact review GUI
→ TypeScript framework generation
→ then English/Arabic test generation
```

Why?

Natural-language test generation depends on knowing the app structure first. A request like “add a test for creating a task” cannot reliably generate correct Playwright code until the system already knows:

- where the Task page is
- which role can access it
- what the stable locators are
- what pages/components/flows already exist
- what assertions are observable
- where the generated code should be placed

So the first product milestone is **discovery and app-map generation**, not test generation.

## What this platform does

The platform will eventually support this kind of workflow:

```txt
1. Open GUI
2. Configure model provider/API key
3. Connect Playwright MCP
4. Configure target app URL and roles
5. Run app discovery
6. Review navigation tree, pages, components, locators
7. Generate TypeScript Playwright framework
8. Add tests from English or Arabic requests
9. Validate and run generated tests
10. Detect drift in future app versions
```

## Technology split

```txt
Python backend/orchestrator:
- GUI backend API
- pipeline/stage orchestration
- model routing
- MCP integration
- artifact generation
- validation
- file generation

React or Streamlit GUI:
- stage dashboard
- model configuration
- MCP status
- discovery progress
- artifact viewer
- review queues

TypeScript Playwright project:
- generated page objects
- generated component objects
- generated flows
- generated assertions
- generated specs
```

## Important constraints from the discussion

- No source-code access is assumed.
- Runtime discovery is the main source of truth.
- Playwright MCP is used for browser exploration, not as the whole brain.
- Playwright Codegen can help, but only as a helper/manual-seeding tool.
- AI models must be swappable.
- The system starts with API-key models first.
- Local Ollama models are a later stage due to resource constraints.
- The user plans to use Codex in the IDE to build the system, not necessarily inside the runtime pipeline.
- The generated automation framework must be TypeScript Playwright.
- The control/orchestration system must be Python.
- The GUI must support adding future stages without major redesign.

## Recommended reading order

Give this order to your IDE coding agent:

1. `00_START_HERE.md`
2. `01_FULL_IDEA_OVERVIEW.md`
3. `02_FINAL_ARCHITECTURE_DECISIONS.md`
4. `03_VERSION_ROADMAP.md`
5. `04_REPOSITORY_STRUCTURE.md`
6. `05_GUI_AND_STAGE_REGISTRY.md`
7. `06_MODEL_PROVIDER_ROUTER.md`
8. `07_PLAYWRIGHT_MCP_DISCOVERY.md`
9. `08_PLAYWRIGHT_CODEGEN_HELPER.md`
10. `09_ARTIFACTS_AND_SCHEMAS.md`
11. `10_PIPELINE_STAGES_DETAILED.md`
12. `11_GENERATED_TYPESCRIPT_FRAMEWORK.md`
13. `12_ENGLISH_ARABIC_TEST_GENERATION.md`
14. `13_VALIDATION_AND_REVIEW_GATES.md`
15. `14_PYTHON_BACKEND_DESIGN.md`
16. `15_API_AND_GUI_ENDPOINTS.md`
17. `16_IMPLEMENTATION_PLAN_BY_VERSION.md`
18. `17_IDE_AGENT_SUPER_PROMPTS.md`
19. `18_DEFINITION_OF_DONE_CHECKLISTS.md`

## First milestone

The first milestone is:

```txt
Open GUI
→ configure Gemini 3.1 Pro provider profile
→ connect Playwright MCP
→ enter app URL and role/session
→ run safe discovery
→ create navigation.tree.json
→ create page.catalog.json
→ create component.catalog.json
→ create locator.registry.json
→ review artifacts in GUI
```

No test generation is required for the first milestone.

## Final rule

Everything important must become an artifact.

Do not allow hidden state inside a model conversation to become the system’s source of truth.
