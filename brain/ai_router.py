"""Provider selection and narrow fallback policy."""
import logging
from .gemini import ProviderError


class AIRouter:
    def __init__(self, primary, fallback=None, logger: logging.Logger | None = None):
        self.primary = primary
        self.fallback = fallback
        self.logger = logger or logging.getLogger(__name__)
        self.last_provider = None

    async def generate(self, messages: list[dict[str, str]], system: str = "") -> str:
        try:
            result = await self.primary.generate(messages, system)
            self.last_provider = self.primary.name
            return result
        except ProviderError as error:
            self.logger.warning("Primary AI provider failed: %s", error)
            if not error.retryable or self.fallback is None:
                raise
        result = await self.fallback.generate(messages, system)
        self.last_provider = self.fallback.name
        return result
"""Provider selection and narrow fallback policy."""
import logging
from .gemini import ProviderError


class AIRouter:
    def __init__(self, primary, fallback=None, logger: logging.Logger | None = None):
        self.primary = primary
        self.fallback = fallback
        self.logger = logger or logging.getLogger(__name__)
        self.last_provider = None

    async def generate(self, messages: list[dict[str, str]], system: str = "") -> str:
        try:
            result = await self.primary.generate(messages, system)
            self.last_provider = self.primary.name
            return result
        except ProviderError as error:
            self.logger.warning("Primary AI provider failed: %s", error)
            if not error.retryable or self.fallback is None:
                raise
        result = await self.fallback.generate(messages, system)
        self.last_provider = self.fallback.name
        return result
