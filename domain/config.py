"""
Domain 層 - 配置值物件定義

這些是純數據結構，描述 LLM Provider 的配置需求
它們屬於 domain 層，因為描述的是業務概念，而非技術實作細節
"""

from dataclasses import dataclass


@dataclass(frozen=True)
class OpenAIConfig:
    """OpenAI 配置值物件"""
    api_key: str
    model: str
    endpoint: str
    temperature: float

    def __post_init__(self):
        if not self.api_key:
            raise ValueError("OpenAI API key is required")
        if not (0 <= self.temperature <= 2):
            raise ValueError("Temperature must be between 0 and 2")


@dataclass(frozen=True)
class AnthropicConfig:
    """Anthropic 配置值物件"""
    api_key: str
    model: str
    endpoint: str
    max_tokens: int

    def __post_init__(self):
        if not self.api_key:
            raise ValueError("Anthropic API key is required")
        if self.max_tokens <= 0:
            raise ValueError("max_tokens must be positive")


@dataclass(frozen=True)
class GeminiConfig:
    """Gemini 配置值物件"""
    api_key: str
    model: str
    endpoint: str
    temperature: float

    def __post_init__(self):
        if not self.api_key:
            raise ValueError("Gemini API key is required")
        if not (0 <= self.temperature <= 1):
            raise ValueError("Temperature must be between 0 and 1")
