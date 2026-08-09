"""Validated tool execution; no arbitrary command execution exists here."""
import logging
from brain.intent import Intent
from .registry import ToolRegistry
from .validator import validate_intent


class ToolExecutor:
    def __init__(self, registry: ToolRegistry, logger: logging.Logger | None = None):
        self.registry, self.logger = registry, logger or logging.getLogger(__name__)

    def execute(self, intent: Intent):
        validate_intent(intent, self.registry)
        tool = self.registry.get(intent.name)
        self.logger.info("Tool: %s", tool.name)
        return tool.executor(**intent.arguments)
