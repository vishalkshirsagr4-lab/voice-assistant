"""Validated structured intents returned by the language model."""
from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class Intent:
    name: str
    arguments: dict[str, Any] = field(default_factory=dict)
    requires_confirmation: bool = False

    def __post_init__(self) -> None:
        if not self.name or not self.name.isupper():
            raise ValueError("intent name must be a non-empty uppercase string")
        if not isinstance(self.arguments, dict):
            raise TypeError("intent arguments must be an object")

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Intent":
        if not isinstance(payload, dict):
            raise ValueError("intent must be a JSON object")
        name = payload.get("intent") or payload.get("name")
        arguments = payload.get("arguments", {})
        confirmation = payload.get("requires_confirmation", False)
        if not isinstance(name, str) or not isinstance(arguments, dict) or not isinstance(confirmation, bool):
            raise ValueError("malformed intent")
        return cls(name=name.upper(), arguments=arguments, requires_confirmation=confirmation)

    def to_dict(self) -> dict[str, Any]:
        return {"intent": self.name, "arguments": self.arguments, "requires_confirmation": self.requires_confirmation}
