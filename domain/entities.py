"""
Domain Layer - Legacy Entities (Deprecated)

Kept for backward compatibility only.
Use value_objects.py for new code.
"""

from dataclasses import dataclass
from .enums import MessageRole


@dataclass(frozen=True)
class ChatMessage:
    """
    Deprecated: Use SystemPrompt and ConversationMessage instead.

    This class mixed system configuration with conversation messages,
    causing special-case handling in adapters.
    """
    role: MessageRole
    content: str

    def __post_init__(self):
        if not self.content.strip():
            raise ValueError("Message content cannot be empty")
