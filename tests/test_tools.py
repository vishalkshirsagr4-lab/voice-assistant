import pytest
from brain.intent import Intent
from main import build_registry
from tools.executor import ToolExecutor


def test_allowlist_and_argument_validation():
    executor = ToolExecutor(build_registry())
    with pytest.raises(KeyError): executor.execute(Intent("RUN_SHELL", {"command": "rm -rf /"}))
    with pytest.raises(ValueError): executor.execute(Intent("OPEN_APP", {"app": "not-installed"}))
    with pytest.raises(ValueError): executor.execute(Intent("GET_BATTERY", {"anything": "x"}))
