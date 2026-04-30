# 01 — Full Idea Overview

## 1. The project in one sentence

Build a **Python GUI-based AI orchestration platform** that uses multiple AI providers and Playwright MCP to discover a live web application, produce structured QA automation artifacts, and generate/maintain a TypeScript Playwright automation framework.

## 2. Why we are building this

The goal is to make automation testing smarter and more scalable without requiring direct source-code access.

Instead of manually writing page objects, locators, flows, and tests from scratch, the platform will:

1. explore the live system
2. understand its navigation/pages/components
3. store this knowledge in versioned artifacts
4. generate Playwright framework files from those artifacts
5. later accept English or Arabic test requests and place the generated test code in the correct design structure

## 3. The big shift in thinking

Originally, the system idea included starting from English/Arabic test generation.

After analysis, that is not the best first move.

The better approach is:

```txt
Discover the app first.
Generate app knowledge first.
Generate tests later.
```

This is because reliable test generation requires app knowledge.

## 4. What the platform should feel like

From the GUI, the user should see stages like:

```txt
Project Setup
Model Configuration
MCP Connection
Runtime Discovery
App Map Builder
Locator Registry
Manual Codegen Helper
Artifact Review
Framework Generation
Test Generation
Validation
Run Tests
Drift Detection
```

Each stage should have:

- status
- inputs
- outputs
- logs
- errors
- generated artifacts
- review actions

## 5. Core principles

### 5.1 Artifact-first

Every major step writes a structured file.

Examples:

- `navigation.tree.json`
- `page.catalog.json`
- `component.catalog.json`
- `locator.registry.json`
- `generation.plan.json`
- `validation.report.json`

The artifacts are the source of truth.

### 5.2 Modular workers

Every stage is a worker.

A worker:

- reads input artifacts
- validates inputs
- performs one job
- writes output artifacts
- reports status to GUI

### 5.3 AI-provider agnostic

The system must not depend on one model provider.

The platform should support:

- Gemini 3.1 Pro first
- Kimi K2 Thinking later
- DeepSeek V4 Pro later
- GLM-5.1 later
- local Ollama later
- future models later

### 5.4 Playwright MCP as runtime discovery

Playwright MCP is not the whole system.

It is the tool layer for browser exploration.

The Python orchestrator decides:

- what to explore
- which model to call
- which MCP action to run
- which artifact to write
- when to stop

### 5.5 GUI-first orchestration

Because the system has many stages and will grow later, the GUI must be designed around a dynamic stage registry.

Adding a future stage should not require rewriting the GUI.

### 5.6 TypeScript Playwright output

The generated automation framework should be TypeScript Playwright because Playwright is strongest and most common in TypeScript/JavaScript environments.

Python orchestrates; TypeScript tests execute.

## 6. Main user journeys

### Journey 1 — First discovery run

```txt
User opens GUI
→ creates project
→ configures model provider
→ connects Playwright MCP
→ adds app URL
→ adds role/session information
→ runs discovery
→ reviews navigation tree and locator registry
```

### Journey 2 — Manual seeding with Codegen

```txt
User records a workflow using Playwright Codegen
→ platform imports codegen output
→ extracts locators/actions/assertions
→ updates locator registry and flow seeds
→ user reviews results
```

### Journey 3 — Generate framework

```txt
User approves app-map artifacts
→ system creates TypeScript Playwright project
→ generates pages/components/flows/assertions
→ validates TypeScript code
```

### Journey 4 — Add test later from English or Arabic

```txt
User writes English or Arabic request
→ system normalizes request
→ maps it to app-map artifacts
→ creates generation plan
→ writes TypeScript spec in the correct folder
→ validates and optionally runs it
```

## 7. What makes this system different

This is not just an AI prompt that writes Playwright tests.

It is a real QA automation platform with:

- stages
- artifacts
- GUI
- model routing
- safe browser exploration
- review queues
- generated framework structure
- future extensibility

## 8. What we should not do

Do not:

- generate tests directly from user text at the beginning
- rely only on raw Playwright Codegen output
- let AI click destructive buttons freely
- hardcode Gemini forever
- mix business flows into page objects
- create tests before locator/app-map quality is acceptable
- store important knowledge only in chat history

## 9. Final product vision

The final product should become a QA automation workbench:

```txt
Discover → Review → Generate → Validate → Run → Improve → Repeat
```

It should help the tester move faster while still keeping control over quality.
