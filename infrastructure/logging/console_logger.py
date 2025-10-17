"""
Infrastructure/Logging - Console Logger Adapter
"""

from use_cases import IUsageLogger
from domain import ChatResponse


class ConsoleLogger(IUsageLogger):
    """
    控制台日誌記錄器（實作 IUsageLogger Port）

    將使用情況輸出到標準輸出
    """

    def log_usage(self, response: ChatResponse) -> None:
        """
        記錄 LLM 使用情況到控制台

        Args:
            response: LLM 回應（包含 provider, model, tokens 等資訊）
        """
        print(
            f"[USE CASE] Provider: {response.provider}, "
            f"Model: {response.model}, "
            f"Tokens: {response.tokens_used}"
        )
