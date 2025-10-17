"""
Infrastructure/Factories - LLM 服務工廠
"""

from use_cases import ILLMService
from infrastructure.config import EnvironmentLLMConfigProvider
from infrastructure.llm import OpenAIService, AnthropicService, GeminiService


class LLMServiceFactory:
    """
    LLM 服務工廠（Frameworks 層）

    負責根據配置創建對應的 LLM Service
    知道所有具體的 Service 類別和 Config 類別
    """

    @staticmethod
    def create(config_provider: EnvironmentLLMConfigProvider) -> ILLMService:
        """
        根據配置創建對應的 LLM Service

        Args:
            config_provider: 配置提供者（具體類別）

        Returns:
            ILLMService: LLM 服務實例（抽象介面）

        Raises:
            ValueError: 配置無效或不完整
        """
        provider_type = config_provider.get_provider_type()
        timeout = config_provider.get_timeout()

        if provider_type == "openai":
            openai_config = config_provider.get_openai_config()
            if not openai_config:
                raise ValueError(
                    "OpenAI provider selected but configuration is missing. "
                    "Please set OPENAI_API_KEY."
                )

            return OpenAIService(
                api_key=openai_config.api_key,
                model=openai_config.model,
                endpoint=openai_config.endpoint,
                temperature=openai_config.temperature,
                timeout=timeout
            )

        elif provider_type == "anthropic":
            anthropic_config = config_provider.get_anthropic_config()
            if not anthropic_config:
                raise ValueError(
                    "Anthropic provider selected but configuration is missing. "
                    "Please set ANTHROPIC_API_KEY."
                )

            return AnthropicService(
                api_key=anthropic_config.api_key,
                model=anthropic_config.model,
                endpoint=anthropic_config.endpoint,
                max_tokens=anthropic_config.max_tokens,
                timeout=timeout
            )

        elif provider_type == "gemini":
            gemini_config = config_provider.get_gemini_config()
            if not gemini_config:
                raise ValueError(
                    "Gemini provider selected but configuration is missing. "
                    "Please set GEMINI_API_KEY."
                )

            return GeminiService(
                api_key=gemini_config.api_key,
                model=gemini_config.model,
                endpoint=gemini_config.endpoint,
                temperature=gemini_config.temperature,
                timeout=timeout
            )

        else:
            # 理論上不會執行到這裡（config_provider 已驗證）
            raise ValueError(f"Unsupported provider: {provider_type}")
