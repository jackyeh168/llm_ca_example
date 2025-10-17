"""
Infrastructure/LLM - OpenAI Service Adapter
"""

import asyncio
from typing import List, Dict, Any
import aiohttp

from use_cases import ILLMService
from domain import ChatRequest, ChatResponse


class OpenAIService(ILLMService):
    """
    OpenAI API Adapter implementing ILLMService port.

    OpenAI natively supports system messages in the messages array,
    enabling straightforward conversion from ChatRequest.
    """

    def __init__(
        self,
        api_key: str,
        model: str,
        endpoint: str,
        temperature: float,
        timeout: int
    ):
        self._api_key = api_key
        self._model = model
        self._endpoint = endpoint
        self._temperature = temperature
        self._timeout = timeout

    async def chat(self, request: ChatRequest) -> ChatResponse:
        """
        Implement ILLMService.chat for OpenAI API.

        OpenAI message format:
        [
            {"role": "system", "content": "..."},
            {"role": "user", "content": "..."},
            {"role": "assistant", "content": "..."}
        ]
        """
        url = f"{self._endpoint}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json"
        }

        messages: List[Dict[str, Any]] = [
            {"role": "system", "content": request.system_prompt.content}
        ]

        for msg in request.conversation:
            messages.append({
                "role": msg.role,
                "content": msg.content
            })

        payload = {
            "model": self._model,
            "messages": messages,
            "temperature": self._temperature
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
                            f"OpenAI API error (status {response.status}): {error_text}"
                        )

                    data = await response.json()

                    return ChatResponse(
                        message=data["choices"][0]["message"]["content"],
                        tokens_used=data["usage"]["total_tokens"],
                        provider="openai",
                        model=self._model
                    )

            except asyncio.TimeoutError:
                raise TimeoutError(f"OpenAI API timeout after {self._timeout}s")
            except aiohttp.ClientError as e:
                raise RuntimeError(f"OpenAI API network error: {e}")
            except (KeyError, IndexError) as e:
                raise RuntimeError(f"OpenAI API unexpected response format: {e}")
