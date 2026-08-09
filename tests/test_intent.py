import pytest
from brain.intent import Intent
from main import parse_intent


def test_parse_structured_intent():
    intent = parse_intent('{"intent":"OPEN_APP","arguments":{"app":"youtube"}}')
    assert intent.name == "OPEN_APP" and intent.arguments["app"] == "youtube"


def test_reject_malformed_intent():
    with pytest.raises(ValueError): Intent.from_dict({"intent": "open_app", "arguments": []})
