"""Цикл агента з базою знань без звернень до LLM: рішення задає сценарій."""

from agent.loop import run_agent
from eval.citations import check_citations


def scripted(decisions):
    queue = iter(decisions)
    return lambda goal, observations, step, max_steps: next(queue)


def test_search_read_finish(tools):
    decide = scripted([
        {"action": "search_knowledge", "arguments": {"query": "аномалії рівень ізоляції"}},
        {"action": "read_note", "arguments": {"path": "Транзакції/Рівні ізоляції.md"}},
        {"action": "finish", "arguments": {"answer": "Read Committed [[Рівні ізоляції]]"}},
    ])
    state = run_agent("Які рівні ізоляції?", tools, decide=decide)
    assert state.stop_reason == "finish" and state.llm_calls == 3
    assert state.observations[0].startswith("<fragment")
    assert state.observations[1].startswith("<note")
    assert check_citations(state.final_answer, state.observations)["grounded"]


def test_rejected_action_becomes_observation(tools):
    decide = scripted([
        {"action": "delete_note", "arguments": {"path": "Транзакції/ACID.md"}},
        {"action": "finish", "arguments": {"answer": "ok"}},
    ])
    state = run_agent("Тест", tools, decide=decide)
    assert state.observations[0].startswith("ERROR: unknown action")
    assert (tools.vault / "Транзакції" / "ACID.md").exists()


def test_max_steps(tools):
    def endless(*_):
        return {"action": "search_knowledge", "arguments": {"query": "індекс"}}

    state = run_agent("Цикл", tools, decide=endless, max_steps=3)
    assert state.stop_reason == "max_steps" and state.step == 3


def test_citation_check_detects_invented_source():
    obs = ['<fragment source="[[ACID#Приклад]]" path="Транзакції/ACID.md">x</fragment>']
    result = check_citations("Текст [[ACID#Приклад]] і [[Вигадана нотатка]]", obs)
    assert result == {"cited": 2, "valid": 1, "invalid": ["Вигадана нотатка"], "grounded": False}
