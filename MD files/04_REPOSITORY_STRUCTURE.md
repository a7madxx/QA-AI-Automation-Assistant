# 04 — Repository Structure

This file defines the recommended repository layout.

## Top-level structure

```txt
qa-ai-automation-assistant/
  backend/
  frontend/
  generated-tests/
  docs/
  examples/
  runs/
  .env.example
  README.md
```

## Backend structure

```txt
backend/
  pyproject.toml
  README.md

  app/
    __init__.py
    main.py

    api/
      __init__.py
      routes_stages.py
      routes_runs.py
      routes_models.py
      routes_mcp.py
      routes_artifacts.py
      routes_discovery.py
      routes_generation.py
      routes_validation.py

    core/
      __init__.py
      config.py
      logging.py
      errors.py
      ids.py
      paths.py
      run_context.py
      artifact_store.py
      stage_status.py

    schemas/
      __init__.py
      base.py
      stage.py
      run.py
      model.py
      mcp.py
      artifacts.py
      discovery.py
      app_map.py
      locators.py
      generation.py
      validation.py
      test_request.py
      scenario.py

    stages/
      __init__.py
      registry.py
      definitions.py
      executor.py
      dependencies.py

    providers/
      __init__.py
      ai/
        __init__.py
        base.py
        router.py
        structured_runner.py
        gemini_provider.py
        kimi_provider.py
        deepseek_provider.py
        glm_provider.py
        ollama_provider.py
        fake_provider.py
      mcp/
        __init__.py
        playwright_mcp_client.py
      storage/
        __init__.py
        file_artifact_store.py

    workers/
      __init__.py
      base.py
      configure_project.py
      configure_models.py
      connect_playwright_mcp.py
      runtime_discovery.py
      build_app_map.py
      build_locator_registry.py
      import_codegen.py
      generate_framework.py
      normalize_test_request.py
      map_scenario.py
      generate_test.py
      validate_outputs.py
      run_tests.py
      detect_drift.py

    discovery/
      __init__.py
      exploration_policy.py
      safe_action_classifier.py
      state_key.py
      state_graph.py
      observation_normalizer.py
      page_classifier.py
      component_extractor.py
      locator_ranker.py

    generators/
      __init__.py
      ts_project_generator.py
      page_generator.py
      component_generator.py
      flow_generator.py
      assertion_generator.py
      fixture_generator.py
      spec_generator.py
      registry_generator.py
      templates/
        page.ts.j2
        component.ts.j2
        flow.ts.j2
        assertion.ts.j2
        fixture.ts.j2
        spec.ts.j2

    validators/
      __init__.py
      schema_validator.py
      artifact_validator.py
      locator_validator.py
      generation_validator.py
      typescript_validator.py
      safety_validator.py

    services/
      __init__.py
      model_service.py
      mcp_service.py
      artifact_service.py
      discovery_service.py
      generation_service.py
      validation_service.py

    tests/
      unit/
      integration/
      fixtures/
```

## Frontend structure

Recommended real product option: React + TypeScript.

```txt
frontend/
  package.json
  vite.config.ts
  tsconfig.json

  src/
    main.tsx
    App.tsx

    api/
      client.ts
      stagesApi.ts
      runsApi.ts
      modelsApi.ts
      mcpApi.ts
      artifactsApi.ts

    pages/
      DashboardPage.tsx
      ProjectPage.tsx
      ModelsPage.tsx
      MCPPage.tsx
      DiscoveryPage.tsx
      ArtifactsPage.tsx
      GenerationPage.tsx
      ValidationPage.tsx
      RunsPage.tsx
      SettingsPage.tsx

    components/
      layout/
        Sidebar.tsx
        TopBar.tsx
        MainLayout.tsx
      stages/
        StageCard.tsx
        StageTimeline.tsx
        StageDetailPanel.tsx
        StageInputsPanel.tsx
        StageOutputsPanel.tsx
      artifacts/
        ArtifactTree.tsx
        JsonViewer.tsx
        LocatorTable.tsx
        PageCatalogTable.tsx
        NavigationTreeView.tsx
      models/
        ModelProfileForm.tsx
        ProviderStatusCard.tsx
      logs/
        LogViewer.tsx
      common/
        StatusBadge.tsx
        ConfirmDialog.tsx
        ErrorPanel.tsx

    state/
      stageStore.ts
      runStore.ts
      settingsStore.ts

    types/
      stage.ts
      run.ts
      model.ts
      artifact.ts
```

## Generated TypeScript Playwright structure

```txt
generated-tests/
  package.json
  playwright.config.ts
  tsconfig.json
  .gitignore

  playwright/
    .auth/
      admin.json
      user.json

  src/
    pages/
      LoginPage.ts
      DashboardPage.ts
      TaskListPage.ts
      CreateTaskPage.ts

    components/
      TopNav.ts
      SideNav.ts
      DataTable.ts
      Modal.ts
      Toast.ts
      FilterPanel.ts
      Pagination.ts

    flows/
      AuthFlow.ts
      TaskFlow.ts

    assertions/
      PageAssertions.ts
      ToastAssertions.ts
      TaskAssertions.ts

    fixtures/
      roleFixtures.ts
      appFixture.ts
      testDataFixtures.ts

    registry/
      routes.ts
      pages.ts
      locators.ts

  tests/
    generated/
    smoke/
    regression/
    review-required/

  test-data/
    users.ts
    tasks.ts

  reports/
  traces/
  screenshots/
```

## Runs folder structure

Every run should create a self-contained folder.

```txt
runs/
  run-2026-04-30-001/
    run.request.json
    run.status.json

    logs/
      run.events.jsonl
      model.calls.jsonl
      mcp.events.jsonl

    artifacts/
      config/
        project.config.snapshot.json
        model.config.snapshot.json

      discovery/
        exploration.policy.json
        exploration.events.jsonl
        snapshot.index.json
        dom.observations.json

      app-map/
        navigation.tree.json
        route.observations.json
        role.access.map.json
        page.catalog.json
        component.catalog.json

      locators/
        locator.registry.json
        locator.review.queue.json
        manual.locator.overrides.json

      codegen/
        codegen.raw.spec.ts
        codegen.actions.json
        codegen.locators.json
        flow.seed.json

      generation/
        generation.plan.json
        generated.files.json

      validation/
        validation.report.json

      scenarios/
        test.request.json
        scenario.normalized.json
        scenario.mapping.json
        scenario.blockers.json

      execution/
        execution.report.json

      drift/
        drift.report.json
```

## Why this structure works

- Backend and frontend are cleanly separated.
- Generated Playwright framework is not mixed with orchestrator code.
- Runs are reproducible.
- Artifacts can be reviewed and compared.
- Future stages can be added without changing the whole repository.
