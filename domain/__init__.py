"""
Domain Layer - Core Business Concepts

Contains:
- Value Objects (value_objects.py)
- Enums (enums.py)
- Configuration Value Objects (config.py)

This layer has zero dependencies on external frameworks.
"""

from .enums import MessageRole
from .entities import ChatMessage
from .value_objects import SystemPrompt, ConversationMessage, ChatRequest, ChatResponse
from .config import OpenAIConfig, AnthropicConfig, GeminiConfig

__all__ = [
    "MessageRole",
    "ChatMessage",
    "SystemPrompt",
    "ConversationMessage",
    "ChatRequest",
    "ChatResponse",
    "OpenAIConfig",
    "AnthropicConfig",
    "GeminiConfig",
]
