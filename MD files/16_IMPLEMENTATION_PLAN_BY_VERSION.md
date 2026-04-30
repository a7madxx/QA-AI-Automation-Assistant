# 16 — Implementation Plan by Version

This is the practical build plan for the IDE agent.

## Version 0.1 — Backend foundation

### Build tasks

1. Create backend Python project.
2. Add FastAPI app.
3. Add Pydantic schemas.
4. Add config loader.
5. Add artifact store.
6. Add stage definition models.
7. Add static stage registry.
8. Add fake worker execution.
9. Add run folder creation.
10. Add log writer.

### Files to create

```txt
backend/app/main.py
backend/app/core/config.py
backend/app/core/artifact_store.py
backend/app/core/run_context.py
backend/app/core/logging.py
backend/app/schemas/stage.py
backend/app/schemas/run.py
backend/app/stages/registry.py
backend/app/stages/executor.py
backend/app/workers/base.py
```

### Done when

- backend starts
- `/api/stages` returns stages
- a fake stage can run
- a run folder is created

## Version 0.2 — GUI shell

### Build tasks

1. Create React frontend.
2. Add sidebar/layout.
3. Add dashboard page.
4. Add stage cards.
5. Connect to `/api/stages`.
6. Show stage statuses.
7. Add logs panel placeholder.

### Done when

- GUI opens
- stages are visible
- user can click a stage
- fake stage run updates status

## Version 0.3 — Model registry

### Build tasks

1. Add AI provider base interface.
2. Add model profile schema.
3. Add fake provider.
4. Add Gemini provider skeleton.
5. Add model router.
6. Add model config page.
7. Add provider connection test endpoint.
8. Add `model.calls.jsonl` logging.

### Done when

- user can configure Gemini profile
- backend can run test model call
- model calls are logged
- fake provider works in tests

## Version 0.4 — Playwright MCP connection

### Build tasks

1. Add MCP client interface.
2. Add Playwright MCP client skeleton.
3. Add MCP config model.
4. Add `/api/mcp/status`.
5. Add `/api/mcp/test`.
6. Add GUI MCP status screen.
7. Store test connection result artifact.

### Done when

- GUI can show MCP status
- backend can attempt MCP connection
- connection errors are shown clearly

## Version 0.5 — Runtime discovery MVP

### Build tasks

1. Add exploration policy schema.
2. Add roles/session schema.
3. Add safe action classifier.
4. Add discovery worker.
5. Add MCP action logger.
6. Add raw event writer.
7. Add observation writer.
8. Add GUI discovery run screen.

### Done when

- user can start safe discovery
- system writes `exploration.events.jsonl`
- system writes `dom.observations.json`
- GUI shows progress

## Version 0.6 — App-map builder

### Build tasks

1. Add state key generator.
2. Add state graph builder.
3. Add route observation builder.
4. Add navigation tree builder.
5. Add page classifier.
6. Add role access map builder.
7. Add artifact viewer for navigation/pages.

### Done when

- `navigation.tree.json` exists
- `page.catalog.json` exists
- GUI can show discovered pages

## Version 0.7 — Component and locator registry

### Build tasks

1. Add component extractor.
2. Add locator candidate generator.
3. Add locator ranking.
4. Add confidence scoring.
5. Add review queue.
6. Add locator review GUI.
7. Add manual locator override support.

### Done when

- `component.catalog.json` exists
- `locator.registry.json` exists
- low-confidence locators appear in GUI

## Version 0.8 — Codegen helper

### Build tasks

1. Add Codegen upload/paste UI.
2. Add raw spec parser.
3. Extract actions.
4. Extract locators.
5. Extract assertions.
6. Create flow seed.
7. Merge locator suggestions into review queue.

### Done when

- user can import Codegen raw spec
- system creates `flow.seed.json`
- locator suggestions appear for review

## Version 0.9 — Framework generator

### Build tasks

1. Add TypeScript project generator.
2. Add page generator.
3. Add component generator.
4. Add flow generator.
5. Add assertion generator.
6. Add fixture generator.
7. Add registry generator.
8. Add generation plan.

### Done when

- generated-tests project exists
- generated TypeScript files compile
- files follow correct structure

## Version 1.0 — Discovery-to-framework MVP

### Build tasks

1. Wire full pipeline from GUI.
2. Add validation report.
3. Add artifact approval statuses.
4. Add project-level README.
5. Add sample flow.
6. Add end-to-end smoke test.

### Done when

A user can:

```txt
configure project
configure Gemini
connect MCP
run discovery
review artifacts
generate framework
validate framework
```

## Version 1.1 — English/Arabic request intake

### Build tasks

1. Add language detection.
2. Add Arabic normalizer.
3. Add test request schema.
4. Add request normalization worker.
5. Add scenario normalization worker.
6. Add GUI test request page.

### Done when

- English request becomes scenario artifact
- Arabic request becomes scenario artifact
- original Arabic is preserved

## Version 1.2 — Scenario mapping

### Build tasks

1. Add scenario-to-page mapper.
2. Add semantic matching.
3. Add role inference.
4. Add mapping confidence.
5. Add blocker generation.
6. Add GUI mapping preview.

### Done when

- scenario maps to discovered pages/components
- blocked scenarios are explained

## Version 1.3 — Test generation

### Build tasks

1. Add spec generator.
2. Add flow updater.
3. Add assertion updater.
4. Add generated test preview.
5. Add conflict detection.
6. Add validation after write.

### Done when

- generated spec appears in `tests/generated`
- generated spec uses flow/assertion design
- TypeScript validation passes

## Version 1.4 — Test execution

### Build tasks

1. Add backend command runner.
2. Run selected Playwright test.
3. Capture stdout/stderr.
4. Capture Playwright reports.
5. Show results in GUI.

### Done when

- user can run generated test from GUI
- execution report is stored

## Version 1.5 — Drift detection

### Build tasks

1. Compare previous/current navigation tree.
2. Compare pages.
3. Compare locators.
4. Compare role access.
5. Show drift report.

### Done when

- drift report highlights changed/removed pages and locator risk

## Version 2.0 — Local Ollama stage

### Build tasks

1. Add Ollama provider.
2. Configure two local models.
3. Add local embedding index.
4. Add semantic matching using embeddings.
5. Add local fallback rules.

### Done when

- system can use local model for simple tasks
- system can use local embeddings for matching

## Recommended first coding sprint

Build only:

```txt
backend foundation
stage registry
GUI shell
model registry skeleton
fake provider
project config
artifact store
```

Do not start Playwright MCP or test generation until this foundation works.
