import pytest

from main import build_registry, process_turn
from memory.conversation import ConversationMemory
from memory.database import Database
from tools.executor import ToolExecutor
from brain.prompts import build_system_prompt


class FakeRouter:
    def __init__(self, response):
        self.response = response
        self.messages = None
        self.system = None

    async def generate(self, messages, system=""):
        self.messages = messages
        self.system = system
        return self.response


def test_prompt_contains_registered_tool_contracts():
    prompt = build_system_prompt(build_registry().describe())
    assert '"name":"OPEN_APP"' in prompt
    assert '"app":"string"' in prompt
    assert "Never return shell commands" in prompt


@pytest.mark.asyncio
async def test_process_turn_persists_context_and_executes_tool(tmp_path, monkeypatch):
    database = Database(tmp_path / "test.db")
    conversation = ConversationMemory(database, limit=4)
    router = FakeRouter('{"intent":"OPEN_APP","arguments":{"app":"youtube"}}')
    opened = []
    monkeypatch.setattr("main.open_app", lambda app: opened.append(app) or "Opened YouTube.")
    registry = build_registry()

    response = await process_turn("Open YouTube", router, ToolExecutor(registry), conversation, registry)

    assert response == "Opened YouTube."
    assert opened == ["youtube"]
    assert [item["role"] for item in conversation.recent()] == ["user", "assistant"]
    assert router.messages == [{"role": "user", "content": "Open YouTube"}]
    assert '"name":"OPEN_APP"' in router.system
    database.close()


@pytest.mark.asyncio
async def test_process_turn_rejects_unknown_tool(tmp_path):
    database = Database(tmp_path / "test.db")
    conversation = ConversationMemory(database)
    router = FakeRouter('{"intent":"RUN_SHELL","arguments":{"command":"rm -rf /"}}')
    registry = build_registry()

    response = await process_turn("do something", router, ToolExecutor(registry), conversation, registry)

    assert response == "I couldn't safely carry that out."
    assert conversation.recent()[-1]["content"] == response
    database.close()