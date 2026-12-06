"""Write a human review sheet: every rules/judge disagreement, plus a random control sample of
agreements (to check the judge is not wrong in the same way as the rules).

Example (from the project root):
    python -m evaluation.make_review_sheet --judge-model google/gemma-4-31b-it
"""

import argparse
import json
import random
from pathlib import Path

from evaluation.score_veille import JUDGE_PATH, QUESTIONS_PATH, RESULTS_PATH, load_latest_records, score_trial

SHEET_PATH = Path(__file__).parent / "human_review.md"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--judge-model", default="google/gemma-4-31b-it")
    parser.add_argument("--control", type=int, default=10, help="Agreements sampled as a control.")
    parser.add_argument("--seed", type=int, default=7)
    arguments = parser.parse_args()

    questions = {q["id"]: q for q in json.loads(QUESTIONS_PATH.read_text(encoding="utf-8"))}
    judge = {}
    for line in JUDGE_PATH.read_text(encoding="utf-8").splitlines():
        record = json.loads(line)
        if record["judge_model"] == arguments.judge_model and record["verdict"] in {"correct", "incorrect"}:
            judge[record["key"]] = record
    rows = []
    for record in load_latest_records(RESULTS_PATH):
        if record["key"] in judge:
            rule = score_trial(questions[record["question_id"]], record)["auto_correct"]
            rows.append((record, rule, judge[record["key"]]))
    disagreements = [row for row in rows if row[1] != (row[2]["verdict"] == "correct")]
    agreements = [row for row in rows if row[1] == (row[2]["verdict"] == "correct") and row[0]["answer"].strip()]
    control = random.Random(arguments.seed).sample(agreements, min(arguments.control, len(agreements)))

    lines = ["# Human review sheet", "",
             f"{len(disagreements)} disagreements + {len(control)} control agreements (seed {arguments.seed}).",
             "For each trial, decide correct or not against the rubric, then record it in "
             "`human_labels.json` as `\"<key>\": true` or `false`.", ""]
    for title, group in (("Disagreements", disagreements), ("Control sample (rules and judge agree)", control)):
        lines += [f"## {title}", ""]
        for record, rule, verdict in group:
            question = questions[record["question_id"]]
            lines += [f"### `{record['key']}`", "",
                      f"- Rules: {'✅' if rule else '❌'} · Judge: {'✅' if verdict['verdict'] == 'correct' else '❌'}"
                      f" ({verdict['reason']})",
                      f"- **Question:** {question['question']}",
                      f"- **Expected:** {question['expected_answer']}",
                      f"- **Rubric:** {question['rubric']}", "",
                      "**Answer:**", "", "> " + (record["answer"].strip() or "(empty)").replace("\n", "\n> "), "",
                      "**Human verdict:** ☐ correct ☐ incorrect", ""]
    SHEET_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {SHEET_PATH} ({len(disagreements)} disagreements, {len(control)} controls).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
