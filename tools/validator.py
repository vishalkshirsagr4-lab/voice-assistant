"""Common validation for structured intents."""
from typing import Any
from brain.intent import Intent
from .registry import ToolRegistry


def validate_intent(intent: Intent, registry: ToolRegistry) -> None:
    tool = registry.get(intent.name)
    tool.validator(intent.arguments)
    if tool.requires_confirmation and not intent.requires_confirmation:
        raise ValueError(f"{intent.name} requires confirmation")


def required_string(arguments: dict[str, Any], key: str) -> None:
    if not isinstance(arguments.get(key), str) or not arguments[key].strip():
        raise ValueError(f"{key} must be a non-empty string")


def no_arguments(arguments: dict[str, Any]) -> None:
    if arguments: raise ValueError("this tool does not accept arguments")
