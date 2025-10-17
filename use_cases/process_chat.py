"""
Use Cases Layer - Process Chat Use Case
"""

from domain import SystemPrompt, ConversationMessage, ChatRequest
from .ports import ILLMService, IUsageLogger


class ProcessChatUseCase:
    """
    Process chat request use case.

    Encapsulates the business logic for handling chat interactions with LLM services.
    """

    def __init__(
        self,
        llm_service: ILLMService,
        usage_logger: IUsageLogger,
        system_prompt: str
    ):
        if not system_prompt.strip():
            raise ValueError("system_prompt cannot be empty")

        self._llm_service = llm_service
        self._usage_logger = usage_logger
        self._system_prompt = SystemPrompt(system_prompt)

    async def execute(self, user_message: str) -> str:
        """
        Execute chat processing.

        Args:
            user_message: User's message

        Returns:
            AI response message

        Raises:
            ValueError: If input is invalid
        """
        if not user_message.strip():
            raise ValueError("User message cannot be empty")

        request = ChatRequest(
            system_prompt=self._system_prompt,
            conversation=[
                ConversationMessage(role="user", content=user_message)
            ]
        )

        response = await self._llm_service.chat(request)
        self._usage_logger.log_usage(response)

        return response.message
