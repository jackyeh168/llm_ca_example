"""
Infrastructure/Factories - 工廠類別

負責創建和組裝基礎設施層的物件
"""

from .llm_factory import LLMServiceFactory

__all__ = [
    "LLMServiceFactory",
]
