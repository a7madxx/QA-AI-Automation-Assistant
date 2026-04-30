# 02 — Final Architecture Decisions

This file records the important decisions from the full discussion.

## Decision 1 — Python is the control plane

The orchestration system will be written in Python.

Python owns:

- stage orchestration
- GUI backend
- model provider integrations
- Playwright MCP client integration
- artifact storage
- pipeline state
- validation
- file generation

## Decision 2 — TypeScript is the generated Playwright framework language

The generated automation framework will be TypeScript Playwright.

TypeScript owns:

- page objects
- component objects
- flow classes
- assertion helpers
- fixtures
- specs/tests

## Decision 3 — GUI is part of version 1

The GUI is not a future luxury.

It is part of the first serious version because:

- stages need to be visible
- future stages need to be added easily
- artifact review is important
- model configuration should be manageable
- Playwright MCP status and logs need visibility

## Decision 4 — Dynamic stage registry

The GUI must read available stages from a backend registry.

Do not hardcode every stage in the frontend.

A stage definition should include:

- ID
- name
- description
- category
- status
- dependencies
- inputs
- outputs
- enabled/disabled flag
- action buttons

## Decision 5 — Start with discovery, not test generation

English/Arabic test generation depends on discovery output.

Therefore the first implementation stages are:

1. GUI shell
2. model registry
3. Playwright MCP connection
4. runtime discovery
5. app-map artifact generation
6. locator registry
7. artifact review

Test generation comes later.

## Decision 6 — API models first, local Ollama later

Initial model usage will rely on API keys.

The first provider profile will be:

```yaml
provider: gemini
model: gemini-3.1-pro
purpose: discovery_reasoning
```

Future providers:

- Kimi K2 Thinking
- DeepSeek V4 Pro
- GLM-5.1
- local Ollama models

## Decision 7 — Only two local Ollama models later

Due to resource constraints, the local stage should use only two Ollama models.

Recommended later setup:

```txt
qwen3:14b  -> local general reasoning/classification
bge-m3     -> local multilingual embeddings/search
```

If the machine is weak:

```txt
qwen3:8b   -> smaller local general model
bge-m3     -> embeddings/search
```

Do not add local coding models at first because coding work will be handled by Codex in the IDE.

## Decision 8 — Codex is for building the platform, not necessarily runtime generation

Codex will be used as the IDE coding agent to implement the platform.

Inside the platform runtime, model provider routing will be independent.

Meaning:

```txt
Codex = helps developer build the platform
Gemini/Kimi/DeepSeek/GLM/Ollama = runtime reasoning providers used by the platform
```

## Decision 9 — Playwright MCP is not the brain

Playwright MCP is the browser interaction layer.

The Python orchestrator is the controller.

The selected model is the reasoning engine.

Correct structure:

```txt
Python Orchestrator
  → sends browser/tool context to model
  → receives decision
  → calls Playwright MCP tool
  → stores snapshot/observation artifacts
```

## Decision 10 — Playwright Codegen is a helper, not the core generator

Playwright Codegen can help with:

- manual flow recording
- locator harvesting
- assertion seeding
- auth storage state creation
- low-confidence locator review

But Codegen should not be the final test architecture.

Raw Codegen output is procedural. The final framework should use:

- pages
- components
- flows
- assertions
- fixtures
- specs

## Decision 11 — All generated code must come from artifacts

The system must not generate TypeScript files directly from raw browser snapshots or raw user prompts.

Correct flow:

```txt
raw observation
→ normalized artifact
→ reviewed/validated artifact
→ generation plan
→ generated code
```

## Decision 12 — Manual overrides are required

The system must support manual override files for:

- locator overrides
- page aliases
- route aliases
- component corrections
- scenario mapping corrections

Generated output is helpful, but human review must always be possible.

## Decision 13 — No destructive exploration by default

Runtime discovery must block dangerous actions by default:

- delete
- remove
- publish
- approve-final
- disable
- revoke
- logout
- irreversible confirmation

Destructive actions require explicit user permission and usually a safe environment.

## Decision 14 — English/Arabic support comes after app-map

English/Arabic requests will be supported later.

The system should preserve:

- original user text
- detected language
- normalized English intent
- structured scenario

Generated TypeScript identifiers should remain English.

## Decision 15 — The system must be future-model ready

All AI calls must use model profiles.

Workers must call:

```python
model_router.select("discovery_reasoning")
```

not:

```python
model = "gemini-3.1-pro"
```

Provider/model names belong in config.
