# 06 — Model Provider Router

The platform must support multiple AI providers and future models.

## 1. Main principle

Workers should request a **capability profile**, not a hardcoded model.

Bad:

```python
model = "gemini-3.1-pro"
```

Good:

```python
model = model_router.select("discovery_reasoning")
```

## 2. Provider responsibilities

A provider adapter handles:

- authentication
- API request format
- API response parsing
- rate limits
- provider-specific errors
- structured output mode if available

Workers should not know provider-specific details.

## 3. Initial providers

### Gemini provider

First provider to implement.

Initial use:

```txt
discovery reasoning
page classification
component classification
app-map reasoning
```

### Kimi provider

Later provider.

Initial use:

```txt
long tool-use workflows
long-horizon Playwright MCP exploration
multi-step reasoning
```

### DeepSeek provider

Later provider.

Initial use:

```txt
hard reasoning
scenario mapping
artifact analysis
validation review
```

### GLM provider

Later provider.

Initial use:

```txt
agentic engineering
long workflow planning
complex codebase reasoning
```

### Ollama provider

Stage 2 provider.

Initial local setup:

```txt
qwen3:14b or qwen3:8b
bge-m3
```

### Fake provider

Must exist from day one.

Purpose:

- test pipeline without API keys
- generate predictable responses
- run unit tests

## 4. Model profile config

```yaml
model_profiles:
  discovery_reasoning:
    provider: gemini
    model: gemini-3.1-pro
    temperature: 0.2
    max_tokens: 16000
    supports_json: true
    supports_tools: true
    supports_vision: true

  hard_reasoning:
    provider: deepseek
    model: deepseek-v4-pro
    temperature: 0.1
    max_tokens: 16000
    supports_json: true
    supports_tools: false

  long_tool_use:
    provider: kimi
    model: kimi-k2-thinking
    temperature: 0.2
    max_tokens: 32000
    supports_json: true
    supports_tools: true

  agentic_engineering:
    provider: zai
    model: glm-5.1
    temperature: 0.2
    max_tokens: 32000
    supports_json: true
    supports_tools: true

  local_general:
    provider: ollama
    model: qwen3:14b
    temperature: 0.2
    supports_json: true

  local_embedding:
    provider: ollama
    model: bge-m3
    type: embedding
```

## 5. Provider interface

```python
from abc import ABC, abstractmethod
from typing import Any

class AIProvider(ABC):
    @abstractmethod
    async def generate_json(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        json_schema: dict[str, Any],
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> dict[str, Any]:
        pass

    @abstractmethod
    async def generate_text(
        self,
        *,
        model: str,
        system_prompt: str,
        user_prompt: str,
        temperature: float = 0.2,
        max_tokens: int | None = None,
    ) -> str:
        pass
```

## 6. Model router interface

```python
class ModelRouter:
    def __init__(self, config: ModelConfig, providers: dict[str, AIProvider]):
        self.config = config
        self.providers = providers

    def get_profile(self, profile_id: str) -> ModelProfile:
        ...

    def get_provider(self, profile_id: str) -> AIProvider:
        ...

    async def generate_json(self, profile_id: str, request: StructuredRequest) -> dict:
        ...
```

## 7. Model call log

Every model call must be logged.

File:

```txt
runs/<run-id>/logs/model.calls.jsonl
```

Example line:

```json
{
  "timestamp": "2026-04-30T12:00:00Z",
  "runId": "run-2026-04-30-001",
  "stageId": "build-app-map",
  "profileId": "discovery_reasoning",
  "provider": "gemini",
  "model": "gemini-3.1-pro",
  "task": "classify_page",
  "status": "success",
  "latencyMs": 4120,
  "inputTokens": 8200,
  "outputTokens": 1400
}
```

## 8. Fallback strategy

Fallback should be configurable.

Example:

```yaml
fallbacks:
  discovery_reasoning:
    - hard_reasoning
    - long_tool_use

  hard_reasoning:
    - discovery_reasoning

  local_general:
    - discovery_reasoning
```

## 9. Which model profile each stage uses

| Stage | Profile |
|---|---|
| Configure Models | none/fake |
| Playwright MCP connection | none |
| Runtime discovery planning | discovery_reasoning |
| Runtime discovery next-action reasoning | discovery_reasoning or long_tool_use |
| Page classification | discovery_reasoning |
| Component extraction | discovery_reasoning |
| Locator risk explanation | discovery_reasoning |
| Scenario mapping later | hard_reasoning |
| English/Arabic normalization later | discovery_reasoning or local_general |
| Validation summary | discovery_reasoning or local_general |
| Local semantic search later | local_embedding |

## 10. Secrets handling

API keys must not be stored in generated artifacts.

Use `.env` or encrypted local config.

Example `.env`:

```env
GEMINI_API_KEY=...
KIMI_API_KEY=...
DEEPSEEK_API_KEY=...
ZAI_API_KEY=...
OLLAMA_BASE_URL=http://localhost:11434
```

## 11. GUI model screen

The GUI should show:

- provider name
- model name
- active/inactive
- configured API key status without revealing key
- test connection button
- assigned profiles
- latest call errors

## 12. Future model support

To add a future model:

1. add provider adapter if new provider
2. add model profile in config
3. assign profile to stage
4. no worker redesign required
