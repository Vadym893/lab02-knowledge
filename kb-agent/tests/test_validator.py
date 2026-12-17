import pytest

from agent.errors import DecisionError
from agent.validator import validate_decision


def test_valid_decisions():
    validate_decision({"action": "search_knowledge", "arguments": {"query": "3НФ"}})
    validate_decision({"action": "search_knowledge", "arguments": {"query": "3НФ", "tag": "нормалізація"}})
    validate_decision({"action": "read_note", "arguments": {"path": "Транзакції/ACID.md"}})


@pytest.mark.parametrize("decision", [
    {"action": "delete_note", "arguments": {"path": "Транзакції/ACID.md"}},  # дії немає
    {"action": "write_note", "arguments": {"path": "x", "text": "y"}},  # дії запису немає
    {"action": "search_knowledge", "arguments": {}},  # бракує query
    {"action": "search_knowledge", "arguments": {"query": "x", "limit": "5"}},  # зайвий аргумент
    {"action": "read_note", "arguments": {"path": 7}},  # хибний тип
    {"action": "finish"},  # немає arguments
])
def test_invalid_decisions(decision):
    with pytest.raises(DecisionError):
        validate_decision(decision)
