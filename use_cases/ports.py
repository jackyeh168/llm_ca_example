"""
Use Cases Layer - Port Definitions

Ports are abstract interfaces defined by use cases.
Concrete implementations reside in the infrastructure layer.

This follows the Dependency Inversion Principle: high-level modules
(use cases) define the interfaces they need, and low-level modules
(infrastructure) implement them.
"""

from abc import ABC, abstractmethod
from domain import ChatRequest, ChatResponse


class ILLMService(ABC):
    """
    LLM service port defining the contract for chat interactions.

    Accepts ChatRequest which cleanly separates system prompt (behavior config)
    from conversation messages, enabling straightforward adapter implementations.
    """

    @abstractmethod
    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Send chat request and receive response.

        Args:
            request: Chat request containing system prompt and conversation

        Returns:
            ChatResponse: LLM response

        Raises:
            TimeoutError: API request timeout
            RuntimeError: API request failure
        """
        pass


class IUsageLogger(ABC):
    """
    Usage logger port for abstracting logging implementation.

    Allows use case to remain independent of concrete logging mechanisms.
    """

    @abstractmethod
    def log_usage(self, response: ChatResponse) -> None:
        """
        Log LLM usage information.

        Args:
            response: LLM response containing provider, model, tokens metadata
        """
        pass
