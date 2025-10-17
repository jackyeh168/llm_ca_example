"""
Infrastructure/Config - 環境變數配置提供者
"""

import os
from typing import Optional
from domain import OpenAIConfig, AnthropicConfig, GeminiConfig


class EnvironmentLLMConfigProvider:
    """
    從環境變數讀取配置（Frameworks 層）

    注意：這裡沒有抽象介面，因為配置是最外層的關注點
    Main 直接使用這個具體類別
    """

    # 有效的 provider 類型
    VALID_PROVIDERS = {"openai", "anthropic", "gemini"}

    def get_provider_type(self) -> str:
        """獲取 Provider 類型"""
        provider = os.getenv("LLM_PROVIDER", "openai").lower()

        if provider not in self.VALID_PROVIDERS:
            raise ValueError(
                f"Invalid provider '{provider}'. "
                f"Must be one of: {', '.join(self.VALID_PROVIDERS)}"
            )

        return provider

    def get_openai_config(self) -> Optional[OpenAIConfig]:
        """獲取 OpenAI 配置"""
        api_key = os.getenv("OPENAI_API_KEY")
        if not api_key:
            return None

        try:
            return OpenAIConfig(
                api_key=api_key,
                model=os.getenv("OPENAI_MODEL", "gpt-4"),
                endpoint=os.getenv("OPENAI_ENDPOINT", "https://api.openai.com/v1"),
                temperature=float(os.getenv("OPENAI_TEMPERATURE", "0.7"))
            )
        except ValueError as e:
            raise ValueError(f"Invalid OpenAI configuration: {e}")

    def get_anthropic_config(self) -> Optional[AnthropicConfig]:
        """獲取 Anthropic 配置"""
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            return None

        try:
            return AnthropicConfig(
                api_key=api_key,
                model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4.5"),
                endpoint=os.getenv("ANTHROPIC_ENDPOINT", "https://api.anthropic.com/v1"),
                max_tokens=int(os.getenv("ANTHROPIC_MAX_TOKENS", "4096"))
            )
        except ValueError as e:
            raise ValueError(f"Invalid Anthropic configuration: {e}")

    def get_gemini_config(self) -> Optional[GeminiConfig]:
        """獲取 Gemini 配置"""
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            return None

        try:
            return GeminiConfig(
                api_key=api_key,
                model=os.getenv("GEMINI_MODEL", "gemini-pro"),
                endpoint=os.getenv(
                    "GEMINI_ENDPOINT",
                    "https://generativelanguage.googleapis.com/v1"
                ),
                temperature=float(os.getenv("GEMINI_TEMPERATURE", "0.7"))
            )
        except ValueError as e:
            raise ValueError(f"Invalid Gemini configuration: {e}")

    def get_max_tokens(self) -> int:
        """獲取最大 token 限制"""
        try:
            max_tokens = int(os.getenv("MAX_TOKENS", "8000"))
            if max_tokens <= 0:
                raise ValueError("MAX_TOKENS must be positive")
            return max_tokens
        except ValueError as e:
            raise ValueError(f"Invalid MAX_TOKENS configuration: {e}")

    def get_timeout(self) -> int:
        """獲取 API 超時時間（秒）"""
        try:
            timeout = int(os.getenv("LLM_TIMEOUT", "30"))
            if timeout <= 0:
                raise ValueError("LLM_TIMEOUT must be positive")
            return timeout
        except ValueError as e:
            raise ValueError(f"Invalid LLM_TIMEOUT configuration: {e}")

    def get_system_prompt(self) -> str:
        """獲取系統提示詞"""
        prompt = os.getenv("SYSTEM_PROMPT", "You are a helpful assistant.")
        if not prompt.strip():
            raise ValueError("SYSTEM_PROMPT cannot be empty")
        return prompt
