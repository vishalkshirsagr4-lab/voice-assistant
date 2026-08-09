"""Gemini provider."""
from typing import Any
import httpx


class ProviderError(RuntimeError):
    def __init__(self, message: str, *, retryable: bool = False):
        super().__init__(message)
        self.retryable = retryable


class GeminiProvider:
    name = "Gemini"

    def __init__(self, api_key: str, model: str, client: httpx.AsyncClient | None = None, timeout: float = 20.0):
        self.api_key = api_key
        self.model = model.removeprefix("models/")
        self.client = client
        self.timeout = timeout

    async def generate(self, messages: list[dict[str, str]], system: str = "") -> str:
        if not self.api_key:
            raise ProviderError("Gemini API key is not configured")
        payload: dict[str, Any] = {"contents": [{"role": m["role"], "parts": [{"text": m["content"]}]} for m in messages]}
        if system:
            payload["systemInstruction"] = {"parts": [{"text": system}]}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent"
        own_client = self.client is None
        client = self.client or httpx.AsyncClient(timeout=self.timeout)
        try:
            response = await client.post(url, headers={"x-goog-api-key": self.api_key}, json=payload)
            if response.status_code >= 500 or response.status_code == 429:
                raise ProviderError(f"Gemini temporary HTTP {response.status_code}", retryable=True)
            if response.status_code >= 400:
                raise ProviderError(f"Gemini HTTP {response.status_code}")
            data = response.json()
            return data["candidates"][0]["content"]["parts"][0]["text"]
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
            if isinstance(exc, httpx.HTTPError):
                raise ProviderError("Gemini network error", retryable=True) from exc
            raise ProviderError("Gemini returned a malformed response") from exc
        finally:
            if own_client:
                await client.aclose()
