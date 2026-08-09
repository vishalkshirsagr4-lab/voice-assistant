"""Central allowlist for model-callable tools."""
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    arguments: dict[str, str]
    risk: str
    requires_confirmation: bool
    validator: Callable[[dict[str, Any]], None]
    executor: Callable[..., Any]


class ToolRegistry:
    def __init__(self): self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools: raise ValueError(f"tool already registered: {tool.name}")
        self._tools[tool.name] = tool

    def get(self, name: str) -> Tool:
        try: return self._tools[name]
        except KeyError as exc: raise KeyError(f"unknown tool: {name}") from exc

    def names(self) -> list[str]: return sorted(self._tools)

    def describe(self) -> list[dict[str, Any]]:
        return [{"name": t.name, "description": t.description, "arguments": t.arguments, "risk": t.risk, "requires_confirmation": t.requires_confirmation} for t in self._tools.values()]
