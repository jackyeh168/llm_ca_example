"""
Domain Layer - Value Objects

Value objects are immutable data structures defined by their attributes.
"""

from dataclasses import dataclass
from typing import List, Literal


@dataclass(frozen=True)
class SystemPrompt:
    """System prompt configuration for LLM behavior."""
    content: str

    def __post_init__(self):
        if not self.content.strip():
            raise ValueError("System prompt content cannot be empty")


@dataclass(frozen=True)
class ConversationMessage:
    """Conversation message between user and assistant."""
    role: Literal["user", "assistant"]
    content: str

    def __post_init__(self):
        if not self.content.strip():
            raise ValueError("Message content cannot be empty")
        if self.role not in ("user", "assistant"):
            raise ValueError(f"Invalid role: {self.role}. Must be 'user' or 'assistant'")


@dataclass(frozen=True)
class ChatRequest:
    """
    Complete chat request encapsulating system configuration and conversation history.

    Separates system prompt (behavior configuration) from conversation messages
    to enable clean adapter implementations without special-case handling.
    """
    system_prompt: SystemPrompt
    conversation: List[ConversationMessage]

    def __post_init__(self):
        if not isinstance(self.conversation, list):
            raise ValueError("Conversation must be a list")
        if not self.conversation:
            raise ValueError("Conversation cannot be empty")


@dataclass(frozen=True)
class ChatResponse:
    """LLM response containing the generated message and metadata."""
    message: str
    tokens_used: int
    provider: str
    model: str

    def __post_init__(self):
        if self.tokens_used < 0:
            raise ValueError("Tokens used cannot be negative")
        if not self.message:
            raise ValueError("Response message cannot be empty")
