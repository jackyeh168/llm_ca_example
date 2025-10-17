"""
Infrastructure/LLM - Gemini Service Adapter
"""

import asyncio
from typing import List, Dict, Any
import aiohttp

from use_cases import ILLMService
from domain import ChatRequest, ChatResponse


class GeminiService(ILLMService):
    """
    Google Gemini API Adapter implementing ILLMService port.

    Gemini API characteristics:
    - No separate system prompt parameter
    - Only user/model roles supported
    - System prompt must be prepended to first user message

    Strategy: Explicitly handle system prompt by combining it with
    the first user message, ensuring behavioral consistency.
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
        Implement ILLMService.chat for Gemini API.

        Gemini API format:
        {
            "contents": [
                {"role": "user", "parts": [{"text": "..."}]},
                {"role": "model", "parts": [{"text": "..."}]}
            ],
            "generationConfig": {"temperature": 0.7}
        }

        Prepends system prompt to first user message to maintain behavioral consistency.
        """
        url = (
            f"{self._endpoint}/models/{self._model}:generateContent"
            f"?key={self._api_key}"
        )
        headers = {"Content-Type": "application/json"}

        contents: List[Dict[str, Any]] = []

        for i, msg in enumerate(request.conversation):
            if i == 0 and msg.role == "user":
                combined_content = (
                    f"[System Instructions]\n{request.system_prompt.content}\n\n"
                    f"[User Message]\n{msg.content}"
                )
                contents.append({
                    "role": "user",
                    "parts": [{"text": combined_content}]
                })
            else:
                contents.append({
                    "role": "user" if msg.role == "user" else "model",
                    "parts": [{"text": msg.content}]
                })

        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": self._temperature
            }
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
                            f"Gemini API error (status {response.status}): {error_text}"
                        )

                    data = await response.json()

                    return ChatResponse(
                        message=data["candidates"][0]["content"]["parts"][0]["text"],
                        tokens_used=data.get("usageMetadata", {}).get("totalTokenCount", 0),
                        provider="gemini",
                        model=self._model
                    )

            except asyncio.TimeoutError:
                raise TimeoutError(f"Gemini API timeout after {self._timeout}s")
            except aiohttp.ClientError as e:
                raise RuntimeError(f"Gemini API network error: {e}")
            except (KeyError, IndexError) as e:
                raise RuntimeError(f"Gemini API unexpected response format: {e}")
