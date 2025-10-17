"""
Infrastructure/LLM - Anthropic Service Adapter
"""

import asyncio
from typing import List, Dict, Any
import aiohttp

from use_cases import ILLMService
from domain import ChatRequest, ChatResponse


class AnthropicService(ILLMService):
    """
    Anthropic Claude API Adapter implementing ILLMService port.

    Anthropic API characteristics:
    - System prompt is a separate parameter, not in the messages array
    - Messages array only contains user/assistant roles

    The clean separation in ChatRequest enables straightforward conversion
    without special-case filtering logic.
    """

    def __init__(
        self,
        api_key: str,
        model: str,
        endpoint: str,
        max_tokens: int,
        timeout: int
    ):
        self._api_key = api_key
        self._model = model
        self._endpoint = endpoint
        self._max_tokens = max_tokens
        self._timeout = timeout

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Implement ILLMService.chat for Anthropic API.

        Anthropic API format:
        {
            "model": "...",
            "system": "You are helpful",
            "messages": [
                {"role": "user", "content": "..."},
                {"role": "assistant", "content": "..."}
            ],
            "max_tokens": 4096
        }
        """
        url = f"{self._endpoint}/messages"
        headers = {
            "x-api-key": self._api_key,
            "anthropic-version": "2023-06-01",
            "Content-Type": "application/json"
        }

        messages: List[Dict[str, str]] = []
        for msg in request.conversation:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        payload: Dict[str, Any] = {
            "model": self._model,
            "system": request.system_prompt.content,
            "messages": messages,
            "max_tokens": self._max_tokens
        }

        timeout = aiohttp.ClientTimeout(total=self._timeout)

        async with aiohttp.ClientSession() as session:
            try:
                async with session.post(
                    url, headers=headers, json=payload, timeout=timeout
                ) as response:
                    if response.status != 200:
                        error_text = await response.text()
                        raise RuntimeError(
                            f"Anthropic API error (status {response.status}): {error_text}"
                        )

                    data = await response.json()

                    return ChatResponse(
                        message=data["content"][0]["text"],
                        tokens_used=(
                            data["usage"]["input_tokens"] +
                            data["usage"]["output_tokens"]
                        ),
                        provider="anthropic",
                        model=self._model
                    )

            except asyncio.TimeoutError:
                raise TimeoutError(f"Anthropic API timeout after {self._timeout}s")
            except aiohttp.ClientError as e:
                raise RuntimeError(f"Anthropic API network error: {e}")
            except (KeyError, IndexError) as e:
                raise RuntimeError(f"Anthropic API unexpected response format: {e}")
