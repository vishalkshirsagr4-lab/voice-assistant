"""OpenRouter fallback provider using its OpenAI-compatible API."""
import httpx
from .gemini import ProviderError


class OpenRouterProvider:
    name = "OpenRouter"

    def __init__(self, api_key: str, model: str = "openai/gpt-4o-mini", client: httpx.AsyncClient | None = None, timeout: float = 20.0):
        self.api_key = api_key
        self.model = model or "openai/gpt-4o-mini"
        self.client = client
        self.timeout = timeout

    async def generate(self, messages: list[dict[str, str]], system: str = "") -> str:
        if not self.api_key:
            raise ProviderError("OpenRouter API key is not configured")
        request_messages = ([{"role": "system", "content": system}] if system else []) + messages
        own_client = self.client is None
        client = self.client or httpx.AsyncClient(timeout=self.timeout)
        try:
            response = await client.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model, "messages": request_messages},
            )
            if response.status_code >= 500 or response.status_code == 429:
                raise ProviderError(f"OpenRouter temporary HTTP {response.status_code}", retryable=True)
            if response.status_code >= 400:
                raise ProviderError(f"OpenRouter HTTP {response.status_code}")
            return response.json()["choices"][0]["message"]["content"]
        except (httpx.HTTPError, KeyError, IndexError, TypeError, ValueError) as exc:
            if isinstance(exc, httpx.HTTPError):
                raise ProviderError("OpenRouter network error", retryable=True) from exc
            raise ProviderError("OpenRouter returned a malformed response") from exc
        finally:
            if own_client:
                await client.aclose()
