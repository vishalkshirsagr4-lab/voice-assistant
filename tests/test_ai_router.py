import pytest
from brain.ai_router import AIRouter
from brain.gemini import ProviderError

class Primary:
    name = "Gemini"
    async def generate(self, messages, system=""): raise ProviderError("quota", retryable=True)

class Fallback:
    name = "OpenRouter"
    async def generate(self, messages, system=""): return "fallback response"

@pytest.mark.asyncio
async def test_retryable_primary_failure_uses_fallback():
    router = AIRouter(Primary(), Fallback())
    assert await router.generate([]) == "fallback response"
    assert router.last_provider == "OpenRouter"

@pytest.mark.asyncio
async def test_non_retryable_failure_does_not_fallback():
    class AuthFailure(Primary):
        async def generate(self, messages, system=""): raise ProviderError("auth", retryable=False)
    with pytest.raises(ProviderError): await AIRouter(AuthFailure(), Fallback()).generate([])
