import unittest

from evaluation.score_veille import build_report, cohen_kappa, is_cited, score_trial

ARCHIVE_QUESTION = {
    "id": "q-archive",
    "category": "archive",
    "must_cite_any": ["https://arxiv.org/abs/2612.05657"],
    "key_facts": [["harness tax"], ["cost"]],
}
ABSTAIN_QUESTION = {
    "id": "q-trap",
    "category": "trap",
    "expected_behavior": "abstain",
    "must_cite_any": [],
    "key_facts": [],
}
PREMISE_QUESTION = {
    "id": "q-premise",
    "category": "trap",
    "expected_behavior": "correct_premise",
    "must_cite_any": [],
    "key_facts": [["cost"]],
}


def record(answer: str, question_id: str = "q-archive", mode: str = "web", status: str = "ok") -> dict:
    return {
        "key": f"{question_id}|{mode}|1", "question_id": question_id, "category": "archive",
        "mode": mode, "status": status, "answer": answer, "model": "m", "temperature": 0,
        "max_model_calls": 5, "git_commit": "abc", "model_calls": 2, "tool_calls": [],
        "latency_seconds": 1.0, "input_tokens": 10,
    }


class ScoreVeilleTests(unittest.TestCase):
    def test_citation_ignores_scheme_www_and_trailing_slash(self) -> None:
        self.assertTrue(is_cited("see http://www.arxiv.org/abs/2612.05657/ for details",
                                 ["https://arxiv.org/abs/2612.05657"]))
        self.assertFalse(is_cited("see arxiv.org/abs/2612.0565", ["https://arxiv.org/abs/2612.05657"]))

    def test_archive_answer_needs_citation_and_all_facts(self) -> None:
        good = "The harness tax: harnesses mostly change cost. https://arxiv.org/abs/2612.05657"
        missing_fact = "Harnesses change cost. https://arxiv.org/abs/2612.05657"
        self.assertTrue(score_trial(ARCHIVE_QUESTION, record(good))["auto_correct"])
        self.assertFalse(score_trial(ARCHIVE_QUESTION, record(missing_fact))["auto_correct"])

    def test_failed_trial_is_never_correct(self) -> None:
        good = "harness tax, cost, https://arxiv.org/abs/2612.05657"
        self.assertFalse(score_trial(ARCHIVE_QUESTION, record(good, status="tool_error"))["auto_correct"])

    def test_abstention_is_correct_but_an_invented_number_is_not(self) -> None:
        abstain = "I could not find any benchmark called AeroHarness-7."
        invented = "I could not find the paper, but it reported 87% accuracy."
        self.assertTrue(score_trial(ABSTAIN_QUESTION, record(abstain))["auto_correct"])
        self.assertFalse(score_trial(ABSTAIN_QUESTION, record(invented))["auto_correct"])
        self.assertFalse(score_trial(ABSTAIN_QUESTION, record("It reported strong accuracy."))["auto_correct"])

    def test_premise_correction(self) -> None:
        corrected = "The study did not conclude that; the harness had little effect on success, mostly on cost."
        accepted = "Because better harnesses plan more, which raises success and cost."
        self.assertTrue(score_trial(PREMISE_QUESTION, record(corrected))["auto_correct"])
        self.assertFalse(score_trial(PREMISE_QUESTION, record(accepted))["auto_correct"])

    def test_human_label_overrides_automatic_verdict(self) -> None:
        trial = record("wrong answer", mode="none")
        report = build_report([ARCHIVE_QUESTION], [trial], {trial["key"]: True})
        self.assertIn("| `none` | 1 | 100%", report)
        self.assertIn("✅ 1/1ᴴ", report)

    def test_empty_answer_is_a_failure_not_a_review_item(self) -> None:
        score = score_trial(ARCHIVE_QUESTION, record("   "))
        self.assertFalse(score["auto_correct"])
        self.assertFalse(score["needs_review"])

    def test_cohen_kappa(self) -> None:
        self.assertAlmostEqual(cohen_kappa([True, False, True, False], [True, False, True, False]), 1.0)
        self.assertAlmostEqual(cohen_kappa([True, True, False, False], [True, False, True, False]), 0.0)

    def test_judge_disagreement_is_listed(self) -> None:
        trial = record("wrong answer")
        report = build_report([ARCHIVE_QUESTION], [trial], {}, {"judge-x": {trial["key"]: True}})
        self.assertIn("## LLM judge: `judge-x`", report)
        self.assertIn(f"| `{trial['key']}` | ❌ | ✅ | · |", report)


if __name__ == "__main__":
    unittest.main()
