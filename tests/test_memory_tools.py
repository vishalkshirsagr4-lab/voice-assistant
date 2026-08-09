import pytest

from main import build_registry
from memory.database import Database
from tools.executor import ToolExecutor
from brain.intent import Intent


def test_memory_tools_use_database_and_validate_arguments(tmp_path):
    database = Database(tmp_path / "test.db")
    executor = ToolExecutor(build_registry(database))

    assert executor.execute(Intent("SAVE_MEMORY", {"category": "profile", "key": "name", "value": "Vishal"})) == "Memory saved."
    assert executor.execute(Intent("GET_MEMORY", {"category": "profile", "key": "name"})) == "Vishal"
    with pytest.raises(ValueError):
        executor.execute(Intent("SAVE_MEMORY", {"category": "profile", "key": "name"}))
    with pytest.raises(ValueError):
        executor.execute(Intent("DELETE_MEMORY", {"category": "profile", "key": "name"}))
    assert executor.execute(Intent("DELETE_MEMORY", {"category": "profile", "key": "name"}, True)) == "Memory deleted."
    database.close()