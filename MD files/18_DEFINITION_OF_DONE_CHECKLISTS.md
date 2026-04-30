# 18 — Definition of Done Checklists

Use these checklists to verify each version.

## Version 0.1 checklist

- [ ] Backend project exists.
- [ ] FastAPI app starts.
- [ ] Config loader works.
- [ ] Artifact store works.
- [ ] Stage definitions exist.
- [ ] `/api/stages` works.
- [ ] Run folder can be created.
- [ ] Fake worker can run.
- [ ] Logs can be written.

## Version 0.2 checklist

- [ ] GUI opens.
- [ ] GUI fetches stages from backend.
- [ ] Stage cards display status.
- [ ] Stage detail panel exists.
- [ ] Run button exists for fake stage.
- [ ] Logs/status update after run.

## Version 0.3 checklist

- [ ] AIProvider base interface exists.
- [ ] FakeProvider exists.
- [ ] GeminiProvider skeleton exists.
- [ ] ModelRouter exists.
- [ ] Model profiles are config-driven.
- [ ] Provider test endpoint exists.
- [ ] Model call logs are written.
- [ ] GUI model config page exists.

## Version 0.4 checklist

- [ ] MCP client interface exists.
- [ ] Playwright MCP client skeleton exists.
- [ ] MCP status endpoint exists.
- [ ] MCP test endpoint exists.
- [ ] GUI MCP status panel exists.
- [ ] Connection failures are clear.

## Version 0.5 checklist

- [ ] Exploration policy schema exists.
- [ ] Roles/session schema exists.
- [ ] Safe action classifier exists.
- [ ] Runtime discovery worker exists.
- [ ] Discovery can start from GUI.
- [ ] Discovery writes `exploration.events.jsonl`.
- [ ] Discovery writes `dom.observations.json`.
- [ ] Safe mode blocks dangerous actions.
- [ ] Discovery progress appears in GUI.

## Version 0.6 checklist

- [ ] State graph builder exists.
- [ ] Navigation tree builder exists.
- [ ] Route observations builder exists.
- [ ] Page catalog builder exists.
- [ ] Role access map builder exists.
- [ ] GUI can view navigation tree.
- [ ] GUI can view page catalog.

## Version 0.7 checklist

- [ ] Component catalog exists.
- [ ] Locator registry exists.
- [ ] Locator confidence scoring exists.
- [ ] Locator review queue exists.
- [ ] GUI locator review table exists.
- [ ] Manual locator override file exists.

## Version 0.8 checklist

- [ ] Codegen raw spec can be imported.
- [ ] Actions are parsed.
- [ ] Locators are extracted.
- [ ] Assertions are extracted if present.
- [ ] Flow seed is created.
- [ ] Locator suggestions are added to review queue.
- [ ] Approved locators are not overwritten silently.

## Version 0.9 checklist

- [ ] TypeScript Playwright project scaffold is generated.
- [ ] Page objects are generated.
- [ ] Components are generated.
- [ ] Flows are generated.
- [ ] Assertions are generated.
- [ ] Fixtures are generated.
- [ ] Registry files are generated.
- [ ] `generation.plan.json` exists.
- [ ] Generated code compiles.

## Version 1.0 checklist

- [ ] Full GUI discovery-to-framework flow works.
- [ ] Model provider configured.
- [ ] Playwright MCP connected.
- [ ] Discovery artifacts created.
- [ ] Locator registry reviewed.
- [ ] Framework generated.
- [ ] Validation report created.
- [ ] User can repeat run.

## Version 1.1 checklist

- [ ] English request accepted.
- [ ] Arabic request accepted.
- [ ] Language detection works.
- [ ] Original text preserved.
- [ ] Normalized English intent created.
- [ ] Scenario artifact created.
- [ ] Missing information is detected.

## Version 1.2 checklist

- [ ] Scenario maps to pages.
- [ ] Scenario maps to components.
- [ ] Required role inferred.
- [ ] Mapping confidence exists.
- [ ] Blockers are created when needed.
- [ ] GUI mapping preview exists.

## Version 1.3 checklist

- [ ] Test generation plan exists.
- [ ] Spec file generated in correct folder.
- [ ] Existing flows/assertions reused where possible.
- [ ] New flows/assertions created only when needed.
- [ ] Generated test validates.
- [ ] Duplicate tests are detected.

## Version 1.4 checklist

- [ ] User can run generated test.
- [ ] Execution report is stored.
- [ ] Trace/video/screenshots are linked if available.
- [ ] GUI shows pass/fail.

## Version 1.5 checklist

- [ ] Previous baseline can be selected.
- [ ] Current artifacts compared with baseline.
- [ ] Route changes detected.
- [ ] Page changes detected.
- [ ] Locator changes detected.
- [ ] Drift report shown in GUI.

## Version 2.0 checklist

- [ ] Ollama provider exists.
- [ ] Local general model profile exists.
- [ ] Local embedding model profile exists.
- [ ] Local embedding index exists.
- [ ] System can fallback to local model for suitable tasks.

## Global quality checklist

- [ ] No hardcoded model provider in workers.
- [ ] No generated code written without generation plan.
- [ ] No destructive browser action allowed by default.
- [ ] Every artifact has schema version.
- [ ] Every worker has clear inputs/outputs.
- [ ] GUI reads stage registry dynamically.
- [ ] Manual overrides are supported.
- [ ] Logs are written for model calls and MCP actions.
- [ ] TypeScript framework follows pages/components/flows/assertions design.

## First milestone success statement

The first major success is not “generate test from Arabic.”

The first major success is:

```txt
GUI can run Playwright MCP discovery and produce a reviewable app map and locator registry.
```

That is the foundation everything else depends on.
