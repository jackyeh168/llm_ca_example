# LLM Chat Application - Clean Architecture Implementation

A production-ready example demonstrating proper Clean Architecture implementation in Python, featuring multi-LLM provider support (OpenAI, Anthropic, Google Gemini).

## Table of Contents

- [Architecture Overview](#architecture-overview)
- [Project Structure](#project-structure)
- [Configuration Management](#configuration-management)
- [Key Design Decisions](#key-design-decisions)
- [Installation & Usage](#installation--usage)
- [Testing](#testing)
- [Clean Architecture Principles](#clean-architecture-principles)

## Architecture Overview

This application follows Uncle Bob's Clean Architecture principles with four distinct layers:

```
┌─────────────────────────────────────────────────────┐
│              Main (Composition Root)                │
│  - Assembles dependencies                          │
│  - Wires layers together                           │
└─────────────────────────────────────────────────────┘
                      ↓ depends on
┌─────────────────────────────────────────────────────┐
│            Infrastructure Layer                     │
│  - LLM Adapters (OpenAI, Anthropic, Gemini)       │
│  - Configuration Providers                         │
│  - Logging Adapters                                │
└─────────────────────────────────────────────────────┘
                      ↓ implements
┌─────────────────────────────────────────────────────┐
│             Use Cases Layer                         │
│  - Ports (ILLMService, IUsageLogger)               │
│  - Business Logic (ProcessChatUseCase)             │
└─────────────────────────────────────────────────────┘
                      ↓ uses
┌─────────────────────────────────────────────────────┐
│              Domain Layer                           │
│  - Value Objects (ChatRequest, ChatResponse)       │
│  - Configuration Value Objects                     │
└─────────────────────────────────────────────────────┘
```

### Dependency Rule

**All dependencies point inward:**
- Domain → Nothing (zero dependencies)
- Use Cases → Domain only
- Infrastructure → Use Cases + Domain
- Main → All layers

## Project Structure

```
llm_ca_example/
│
├── domain/                     # Domain Layer (Business Concepts)
│   ├── __init__.py
│   ├── value_objects.py       # SystemPrompt, ConversationMessage, ChatRequest, ChatResponse
│   ├── config.py              # Configuration value objects
│   ├── enums.py               # MessageRole
│   └── entities.py            # Deprecated (kept for backward compatibility)
│
├── use_cases/                  # Use Cases Layer (Application Logic)
│   ├── __init__.py
│   ├── ports.py               # ILLMService, IUsageLogger (Port definitions)
│   └── process_chat.py        # ProcessChatUseCase
│
├── infrastructure/             # Infrastructure Layer (Frameworks & Drivers)
│   ├── config/
│   │   ├── __init__.py
│   │   └── provider.py        # EnvironmentLLMConfigProvider
│   │
│   ├── llm/
│   │   ├── __init__.py
│   │   ├── openai.py          # OpenAIService (ILLMService implementation)
│   │   ├── anthropic.py       # AnthropicService
│   │   └── gemini.py          # GeminiService
│   │
│   ├── logging/
│   │   ├── __init__.py
│   │   └── console_logger.py  # ConsoleLogger (IUsageLogger implementation)
│   │
│   └── factories/
│       ├── __init__.py
│       └── llm_factory.py     # LLMServiceFactory
│
├── adapters/                   # Interface Adapters Layer (currently empty)
│   └── __init__.py
│
├── main.py                     # Composition Root
├── .env.example                # Environment variable template
├── requirements.txt            # Python dependencies
└── README.md                   # This file
```

## Configuration Management

One of the key challenges in Clean Architecture is properly handling configuration. This project demonstrates the correct separation:

### Two-Layer Design

#### Layer 1: Domain Layer - Configuration Value Objects

**Location**: `domain/config.py`

**Purpose**: Define **WHAT** needs to be configured

```python
@dataclass(frozen=True)
class OpenAIConfig:
    """OpenAI configuration value object."""
    api_key: str
    model: str
    endpoint: str
    temperature: float

    def __post_init__(self):
        # Business rules: validation logic
        if not (0 <= self.temperature <= 2):
            raise ValueError("Temperature must be between 0 and 2")
```

**Why in Domain?**
- Pure data structures with zero external dependencies
- Contains business validation rules
- Framework-independent (usable in tests, CLI, web apps)
- "What OpenAI requires" is domain knowledge

#### Layer 2: Infrastructure Layer - Configuration Provider

**Location**: `infrastructure/config/provider.py`

**Purpose**: Define **HOW** to read configuration

```python
class EnvironmentLLMConfigProvider:
    """Reads configuration from environment variables."""

    def get_openai_config(self) -> Optional[OpenAIConfig]:
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return None

        return OpenAIConfig(
            api_key=api_key,
            model=os.getenv("OPENAI_MODEL", "gpt-4"),
            endpoint=os.getenv("OPENAI_ENDPOINT", "https://api.openai.com/v1"),
            temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
        )
```

**Why in Infrastructure?**
- Uses `os.getenv()` - framework dependent
- Easily replaceable (YAML, Vault, K8s ConfigMaps)
- Environment-specific (dev vs prod)

### Configuration Flow

```
Environment Variables (.env)
         ↓
EnvironmentLLMConfigProvider (Infrastructure)
         ↓
OpenAIConfig (Domain Value Object)
         ↓
LLMServiceFactory (Infrastructure)
         ↓
OpenAIService (Infrastructure)
```

### Benefits of This Design

1. **Testability**: Create configs without environment variables
   ```python
   config = OpenAIConfig(api_key="test", model="gpt-4", ...)
   ```

2. **Flexibility**: Easy to add new config sources
   ```python
   class YamlConfigProvider:
       def get_openai_config(self) -> OpenAIConfig:
           data = yaml.load(self.config_file)
           return OpenAIConfig(**data['openai'])
   ```

3. **Framework Independence**: Domain doesn't know about `os.getenv()`

4. **Clean Separation**: WHAT (domain) vs HOW (infrastructure)

## Key Design Decisions

### 1. System Message Handling

**Problem**: Original design mixed system prompts with conversation messages, forcing adapters to filter `MessageRole.SYSTEM`.

**Solution**: Separate domain concepts

```python
@dataclass(frozen=True)
class SystemPrompt:
    """System behavior configuration (not a message)"""
    content: str

@dataclass(frozen=True)
class ConversationMessage:
    """Actual conversation between user and assistant"""
    role: Literal["user", "assistant"]  # No SYSTEM
    content: str

@dataclass(frozen=True)
class ChatRequest:
    """Complete request with clear semantics"""
    system_prompt: SystemPrompt
    conversation: List[ConversationMessage]
```

**Benefits**:
- No special-case filtering in adapters
- Clear semantic separation
- Each adapter handles system prompts according to its API:
  - OpenAI: Adds to messages array
  - Anthropic: Uses separate `system` parameter
  - Gemini: Prepends to first user message

### 2. Port Ownership

**Principle**: "Interfaces belong to the caller, not the implementer" (Dependency Inversion)

```python
# use_cases/ports.py (NOT infrastructure/ports.py)
class ILLMService(ABC):
    """
    Use case defines what it needs.
    Infrastructure implements it.
    """
    @abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResponse:
        pass
```

This allows use cases to remain independent of infrastructure details.

### 3. No ConfigProvider Abstraction (Yet)

**Current**: Main directly uses `EnvironmentLLMConfigProvider`

**Rationale**: YAGNI (You Aren't Gonna Need It)
- Only one config source needed currently
- Easy to add `IConfigProvider` interface later if requirements change
- Avoids premature abstraction

**When to add abstraction**: When you need multiple config sources (YAML, Vault, database)

### 4. Logger Abstraction

**Problem**: Use case was calling `print()` directly

**Solution**: Define `IUsageLogger` port

```python
class IUsageLogger(ABC):
    @abstractmethod
    def log_usage(self, response: ChatResponse) -> None:
        pass
```

**Benefits**:
- Use case independent of logging mechanism
- Easy to swap console → file → cloud logging
- Testable with mock loggers

## Installation & Usage

### Prerequisites

- Python 3.10+
- API key for at least one LLM provider (OpenAI, Anthropic, or Google Gemini)

### Setup

```bash
# 1. Clone the repository
git clone <repository-url>
cd llm_ca_example

# 2. Install dependencies
pip install -r requirements.txt

# 3. Create .env file
cp .env.example .env

# 4. Edit .env and add your API keys
nano .env
```

### Environment Variables

```bash
# Choose your LLM provider
LLM_PROVIDER=anthropic  # or "openai" or "gemini"

# Anthropic Configuration
ANTHROPIC_API_KEY=your-key-here
ANTHROPIC_MODEL=claude-sonnet-4.5
ANTHROPIC_MAX_TOKENS=4096

# OpenAI Configuration (if using OpenAI)
# OPENAI_API_KEY=your-key-here
# OPENAI_MODEL=gpt-4
# OPENAI_TEMPERATURE=0.7

# Gemini Configuration (if using Gemini)
# GEMINI_API_KEY=your-key-here
# GEMINI_MODEL=gemini-pro
# GEMINI_TEMPERATURE=0.7

# General Settings
LLM_TIMEOUT=30
SYSTEM_PROMPT=You are a helpful assistant.
```

### Run

```bash
python main.py
```

## Testing

### Unit Test Example

```python
from domain import SystemPrompt, ConversationMessage, ChatRequest, ChatResponse
from use_cases import ProcessChatUseCase, ILLMService, IUsageLogger

# Mock LLM Service (no real API calls)
class MockLLMService(ILLMService):
    async def chat(self, request: ChatRequest) -> ChatResponse:
        return ChatResponse(
            message=f"Mock response to: {request.conversation[0].content}",
            tokens_used=100,
            provider="mock",
            model="mock-1.0"
        )

# Mock Logger
class MockLogger(IUsageLogger):
    def __init__(self):
        self.logged_responses = []

    def log_usage(self, response: ChatResponse) -> None:
        self.logged_responses.append(response)

# Test
async def test_process_chat():
    use_case = ProcessChatUseCase(
        llm_service=MockLLMService(),
        usage_logger=MockLogger(),
        system_prompt="Be helpful"
    )

    response = await use_case.execute("Hello")
    assert "Mock response" in response
```

**Key Point**: Domain objects (ChatRequest, ChatResponse) can be created directly without environment variables or HTTP calls.

## Clean Architecture Principles

### ✅ Compliance Checklist

- ✅ **Dependency Rule**: All dependencies point inward
- ✅ **Domain Independence**: Zero external dependencies in domain layer
- ✅ **Port Ownership**: Ports defined by use cases, not infrastructure
- ✅ **Dependency Inversion**: High-level modules don't depend on low-level
- ✅ **Single Responsibility**: Each layer has one reason to change
- ✅ **Open/Closed**: Can add new LLM providers without modifying use cases
- ✅ **Liskov Substitution**: All ILLMService implementations are interchangeable
- ✅ **Interface Segregation**: Ports are minimal and focused
- ✅ **Framework Independence**: Business logic doesn't know about aiohttp, os.getenv, etc.
- ✅ **Testability**: Can test use cases without real APIs or environment setup

### Architectural Validation

**Domain Layer** (`domain/`)
```python
# ✅ No imports from use_cases, infrastructure, or main
from dataclasses import dataclass
from typing import List, Literal

# Pure business concepts
```

**Use Cases Layer** (`use_cases/`)
```python
# ✅ Only imports from domain
from domain import ChatRequest, ChatResponse
from abc import ABC, abstractmethod

# Defines ports, implements business logic
```

**Infrastructure Layer** (`infrastructure/`)
```python
# ✅ Imports from use_cases (ports) and domain (value objects)
from use_cases import ILLMService
from domain import ChatRequest, ChatResponse

# Implements ports, handles framework details
```

**Main** (`main.py`)
```python
# ✅ Knows about everything, wires it all together
from infrastructure.config import EnvironmentLLMConfigProvider
from infrastructure.factories import LLMServiceFactory
from infrastructure.logging import ConsoleLogger
from use_cases import ProcessChatUseCase

# Composition Root: assembles and injects dependencies
```

## Common Questions

### Q: Why are config value objects in domain, not infrastructure?

**A**: Configuration parameters define contracts with external services. "OpenAI needs api_key, model, endpoint, temperature" is business knowledge, not implementation detail. The domain defines WHAT is needed; infrastructure defines HOW to obtain it.

### Q: Why no IConfigProvider interface?

**A**: YAGNI - we currently only need environment variables. Adding the interface when we actually need multiple config sources avoids premature abstraction. Easy to add later if needed.

### Q: How to add a new LLM provider?

**A**:
1. Create new adapter in `infrastructure/llm/` implementing `ILLMService`
2. Add config value object in `domain/config.py` (if needed)
3. Add provider method in `EnvironmentLLMConfigProvider`
4. Update `LLMServiceFactory.create()` with new case
5. **Use cases remain unchanged** ✅

### Q: How does this scale to larger applications?

**A**:
- Add more use cases in `use_cases/`
- Add more ports for new capabilities
- Add more adapters in `infrastructure/`
- Dependency rule remains the same
- Each use case stays focused and testable

## References

- [Clean Architecture by Robert C. Martin](https://blog.cleancoder.com/uncle-bob/2012/08/13/the-clean-architecture.html)
- [Dependency Inversion Principle](https://en.wikipedia.org/wiki/Dependency_inversion_principle)
- [Hexagonal Architecture](https://alistair.cockburn.us/hexagonal-architecture/)

## License

MIT

---

**Note**: This project prioritizes architectural clarity over performance optimization. It serves as an educational reference for implementing Clean Architecture in Python.
