import os
import unittest
from unittest.mock import MagicMock, patch

os.environ.setdefault("OPENROUTER_API_KEY", "test-key")  # main.py refuses to import without a key.

from ddgs.exceptions import DDGSException
from langchain_core.messages import AIMessage, HumanMessage, ToolMessage
from langgraph.graph import END

import main


def tool_request(call_id: str, name: str = "web_search") -> AIMessage:
    return AIMessage(content="", tool_calls=[{"id": call_id, "name": name, "args": {"query": "q"}}])


def tool_result(call_id: str, content: str) -> ToolMessage:
    return ToolMessage(content=content, tool_call_id=call_id)


class RouteAfterSearchTests(unittest.TestCase):
    def test_keeps_earlier_evidence_when_a_later_search_fails(self) -> None:
        state = {"tool_mode": "web_archive", "messages": [
            HumanMessage("question"),
            tool_request("1", "search_archive"), tool_result("1", "Title: a relevant paper"),
            tool_request("2"), tool_result("2", "SEARCH_ERROR: unavailable"),
        ]}
        self.assertEqual(main.route_after_search(state), "answer_question")

    def test_ends_when_every_search_of_the_turn_failed(self) -> None:
        state = {"tool_mode": "web", "messages": [
            HumanMessage("old question"), tool_request("0"), tool_result("0", "Title: old evidence"),
            AIMessage("old answer"),
            HumanMessage("new question"),
            tool_request("1"), tool_result("1", "SEARCH_ERROR: unavailable"),
        ]}
        self.assertEqual(main.route_after_search(state), END)


def search_raising(error: Exception):
    """Replace the DDGS client so the test never touches the network."""
    client = MagicMock()
    client.__enter__.return_value.text.side_effect = error
    return patch.object(main, "DDGS", return_value=client)


class WebSearchTests(unittest.TestCase):
    def test_no_results_is_not_reported_as_a_failure(self) -> None:
        with search_raising(DDGSException("No results found.")):
            self.assertEqual(main.web_search.invoke({"query": "x"}), "No search results were found.")

    def test_other_search_errors_are_reported_as_failures(self) -> None:
        with search_raising(DDGSException("https://html.duckduckgo.com 202 Ratelimit")):
            self.assertTrue(main.web_search.invoke({"query": "x"}).startswith("SEARCH_ERROR:"))


class ToolBudgetTests(unittest.TestCase):
    def run_step(self, previous_model_calls: int) -> tuple[MagicMock, list]:
        messages = [HumanMessage("question")]
        for index in range(previous_model_calls):
            messages += [tool_request(str(index)), tool_result(str(index), "Title: evidence")]
        fake_model = MagicMock()
        fake_model.invoke.return_value = AIMessage("answer")
        fake_model.bind_tools.return_value = fake_model
        with patch.object(main, "model", fake_model):
            main.answer_question({"tool_mode": "web_archive", "messages": messages})
        return fake_model, fake_model.invoke.call_args.args[0]

    def test_tools_are_offered_while_budget_remains(self) -> None:
        fake_model, sent = self.run_step(previous_model_calls=main.MAX_MODEL_CALLS - 2)
        fake_model.bind_tools.assert_called_once()
        self.assertNotIn(main.FINAL_ANSWER_INSTRUCTION, [m.content for m in sent])

    def test_last_call_has_no_tools_and_asks_for_an_answer(self) -> None:
        fake_model, sent = self.run_step(previous_model_calls=main.MAX_MODEL_CALLS - 1)
        fake_model.bind_tools.assert_not_called()
        self.assertEqual(sent[-1].content, main.FINAL_ANSWER_INSTRUCTION)


class SystemPromptTests(unittest.TestCase):
    def test_prompt_mentions_only_available_tools(self) -> None:
        self.assertNotIn("search_archive", main.system_prompt("none"))
        self.assertNotIn("web_search", main.system_prompt("none"))
        self.assertIn("web_search", main.system_prompt("web"))
        self.assertNotIn("search_archive", main.system_prompt("web"))
        self.assertIn("search_archive", main.system_prompt("web_archive"))


if __name__ == "__main__":
    unittest.main()
