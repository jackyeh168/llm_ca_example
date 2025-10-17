"""
Domain 層 - 枚舉定義
"""

from enum import Enum


class MessageRole(Enum):
    """訊息角色（Domain 概念）"""
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"
