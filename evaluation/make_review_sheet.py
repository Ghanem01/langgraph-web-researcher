"""Write a human review sheet: every rules/judge disagreement, plus a random control sample of
agreements (to check the judge is not wrong in the same way as the rules).

Tick one box per trial in human_review.md ("[x] correct" or "[x] incorrect"), then import
the ticks into human_labels.json:

Example (from the project root):
    python -m evaluation.make_review_sheet               # write the sheet
    python -m evaluation.make_review_sheet --import-labels  # read the ticks back
"""

import argparse
import json
import random
import re
from pathlib import Path

from evaluation.score_veille import JUDGE_PATH, LABELS_PATH, QUESTIONS_PATH, RESULTS_PATH, load_latest_records, score_trial

SHEET_PATH = Path(__file__).parent / "human_review.md"


def import_labels() -> int:
    """Read the ticked boxes of the sheet and merge them into human_labels.json."""
    labels = json.loads(LABELS_PATH.read_text(encoding="utf-8")) if LABELS_PATH.exists() else {}
    key, imported, unticked = None, 0, []
    for line in SHEET_PATH.read_text(encoding="utf-8").splitlines():
        heading = re.match(r"### `(.+)`", line)
        if heading:
            key = heading.group(1)
        elif line.startswith("**Human verdict:**") and key:
            correct = bool(re.search(r"\[[xX]\] correct", line))
            incorrect = bool(re.search(r"\[[xX]\] incorrect", line))
            if correct == incorrect:
                unticked.append(key)
            else:
                labels[key] = correct
                imported += 1
    LABELS_PATH.write_text(json.dumps(labels, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Imported {imported} labels into {LABELS_PATH.name} ({len(labels)} in total).")
    if unticked:
        print("No single box ticked for:", ", ".join(unticked))
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--judge-model", default="google/gemma-4-31b-it")
    parser.add_argument("--control", type=int, default=10, help="Agreements sampled as a control.")
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--import-labels", action="store_true", help="Read the ticks back into the labels file.")
    arguments = parser.parse_args()
    if arguments.import_labels:
        return import_labels()
    if SHEET_PATH.exists() and re.search(r"^\*\*Human verdict:\*\*.*\[[xX]\]", SHEET_PATH.read_text(encoding="utf-8"), re.M):
        raise SystemExit(f"{SHEET_PATH.name} already has ticks: import them first, or delete it to start over.")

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
             "For each trial, decide against the rubric (not the judge's opinion) and tick exactly one box: "
             "`[x] correct` or `[x] incorrect`. Optional: write why after `Note:`.", ""]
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
                      "**Human verdict:** [ ] correct [ ] incorrect", "", "Note: ", "", "---", ""]
    SHEET_PATH.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote {SHEET_PATH} ({len(disagreements)} disagreements, {len(control)} controls).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
