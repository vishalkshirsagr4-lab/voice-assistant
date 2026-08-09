"""Compact prompts that keep tool execution separate from conversation."""
import json
from typing import Any

SYSTEM_PROMPT = """You are Nezuko, a concise and friendly personal assistant.
Return JSON only when a tool is needed, using this shape:
{"intent":"TOOL_NAME","arguments":{},"requires_confirmation":false}
Never return shell commands, package names, URLs as commands, or arbitrary code.
Use conversation text for ordinary questions. Choose only from the available tools below.
"""

INTENT_PROMPT = """Classify the user request into one available tool, or return {"intent":"CONVERSATION","arguments":{}}.
Choose only from the supplied tool names. Do not invent arguments or tools.
"""


def build_system_prompt(tools: list[dict[str, Any]]) -> str:
	"""Return the system prompt with the current allowlisted tool contracts."""
	tool_catalog = json.dumps(tools, ensure_ascii=True, separators=(",", ":"))
	return f"{SYSTEM_PROMPT}\nAvailable tools:\n{tool_catalog}\n{INTENT_PROMPT}"