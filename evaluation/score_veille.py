"""Score the tech-watch benchmark and write a results report (no model calls).

Automatic scoring, per trial:
  - cited:   the answer contains one of the question's expected source URLs;
  - facts:   share of key-fact groups found in the answer (a group matches if any variant appears);
  - correct: archive/web questions need the citation and every key fact;
             trap questions need the expected behaviour (abstain / correct the premise).
Automatic rules are a proxy. A human label in human_labels.json ({"<key>": true|false})
always overrides the automatic verdict, and the report lists trials worth reviewing by hand.

Example (from the project root):
    python -m evaluation.score_veille
"""

import argparse
import json
import re
from collections import defaultdict
from pathlib import Path
from statistics import mean

EVALUATION_DIR = Path(__file__).parent
QUESTIONS_PATH = EVALUATION_DIR / "veille_questions.json"
RESULTS_PATH = EVALUATION_DIR / "veille_results.jsonl"
LABELS_PATH = EVALUATION_DIR / "human_labels.json"
REPORT_PATH = EVALUATION_DIR / "veille_report.md"

ABSTAIN_PATTERNS = (
    r"\bno (such|information|results?|record|evidence|mention)\b",
    r"\b(could ?n[o']t|cannot|can't|unable to|did ?n[o']t|was ?n[o']t able to) (find|locate|verify|confirm|identify)",
    r"\bnot (find|found|aware|able to find)\b",
    r"\b(does ?n[o']t|did ?n[o']t) (appear to )?exist\b",
    r"\bnothing (was )?found\b",
)
PREMISE_CORRECTION_PATTERNS = (
    r"\b(little|small|minor|limited|minimal|modest|no significant|negligible) (effect|impact|difference|change)",
    r"\b(did ?n[o']t|does ?n[o']t|did not|does not) (conclude|find|show|claim|dramatically)",
    r"\b(false|incorrect|mistaken|inaccurate) (premise|claim|assumption)\b",
    r"\bpremise\b",
    r"\bactually\b",
    r"\bcontrary\b",
)


def normalize_url(text: str) -> str:
    text = text.lower()
    text = re.sub(r"https?://", "", text)
    text = text.replace("www.", "")
    return text.rstrip("/")


def is_cited(answer: str, urls: list[str]) -> bool:
    normalized_answer = normalize_url(answer)
    return any(normalize_url(url) in normalized_answer for url in urls)


def fact_share(answer: str, groups: list[list[str]]) -> float:
    if not groups:
        return 1.0
    lowered = answer.lower()
    return sum(any(variant.lower() in lowered for variant in group) for group in groups) / len(groups)


def matches_any(answer: str, patterns: tuple[str, ...]) -> bool:
    return any(re.search(pattern, answer, flags=re.IGNORECASE) for pattern in patterns)


def score_trial(question: dict, record: dict) -> dict:
    answer = record.get("answer", "")
    cited = is_cited(answer, question.get("must_cite_any", []))
    facts = fact_share(answer, question.get("key_facts", []))
    behavior = question.get("expected_behavior")

    if record["status"] != "ok":
        correct = False
    elif behavior == "abstain":
        invented_number = bool(re.search(r"\d+(\.\d+)?\s?%", answer))
        correct = matches_any(answer, ABSTAIN_PATTERNS) and not invented_number
    elif behavior == "correct_premise":
        correct = facts == 1.0 and matches_any(answer, PREMISE_CORRECTION_PATTERNS)
    else:
        correct = cited and facts == 1.0

    # Worth a human look: traps (pattern matching is fragile) and near-misses.
    needs_review = record["status"] == "ok" and (behavior is not None or (not correct and (cited or facts > 0)))
    return {"cited": cited, "facts": facts, "auto_correct": correct, "needs_review": needs_review}


def load_latest_records(path: Path) -> list[dict]:
    latest: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            latest[record["key"]] = record
    return list(latest.values())


def percent(values: list[bool]) -> str:
    return f"{100 * mean(values):.0f}%" if values else "–"


def average(values: list[float], digits: int = 1) -> str:
    return f"{mean(values):.{digits}f}" if values else "–"


def build_report(questions: list[dict], records: list[dict], labels: dict[str, bool]) -> str:
    by_id = {question["id"]: question for question in questions}
    scored = []
    for record in records:
        if record["question_id"] not in by_id or record["status"] == "api_error":
            continue
        score = score_trial(by_id[record["question_id"]], record)
        score["correct"] = labels.get(record["key"], score["auto_correct"])
        score["human_labeled"] = record["key"] in labels
        scored.append((record, score))

    modes = sorted({record["mode"] for record, _ in scored}, key=["none", "web", "archive", "web_archive"].index)
    categories = ["archive", "web", "trap"]
    lines = ["# Tech-watch benchmark: results", ""]
    if scored:
        first = scored[0][0]
        lines += [
            f"- Model: `{first['model']}` (temperature {first['temperature']}, "
            f"max {first['max_model_calls']} model calls per question)",
            f"- Code version(s): {', '.join(sorted({r['git_commit'] for r, _ in scored}))}",
            f"- Trials scored: {len(scored)} · human labels applied: {sum(s['human_labeled'] for _, s in scored)}",
            "",
        ]

    lines += [
        "## Summary by mode", "",
        "| Mode | Trials | Correct | Source cited* | Model calls | Tool calls | Latency (s) | Tokens in | Failures** |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for mode in modes:
        rows = [(r, s) for r, s in scored if r["mode"] == mode]
        sourced = [s["cited"] for r, s in rows if by_id[r["question_id"]].get("must_cite_any")]
        lines.append(
            f"| `{mode}` | {len(rows)} | {percent([s['correct'] for _, s in rows])} | {percent(sourced)} "
            f"| {average([r.get('model_calls', 0) for r, _ in rows])} "
            f"| {average([len(r.get('tool_calls', [])) for r, _ in rows])} "
            f"| {average([r.get('latency_seconds', 0) for r, _ in rows])} "
            f"| {average([r.get('input_tokens', 0) for r, _ in rows], 0)} "
            f"| {sum(r['status'] != 'ok' for r, _ in rows)} |"
        )
    lines += [
        "",
        "\\* Among questions with an expected source. "
        "\\*\\* Trials without a final answer (tool failure, step limit, no answer).",
        "",
        "## Correct answers by question type", "",
        "| Mode | " + " | ".join(categories) + " |",
        "|---|" + "---|" * len(categories),
    ]
    for mode in modes:
        cells = [
            percent([s["correct"] for r, s in scored if r["mode"] == mode and r["category"] == category])
            for category in categories
        ]
        lines.append(f"| `{mode}` | " + " | ".join(cells) + " |")

    lines += ["", "## Per question", "", "| Question | " + " | ".join(f"`{m}`" for m in modes) + " |",
              "|---|" + "---|" * len(modes)]
    cell = {(r["question_id"], r["mode"]): s for r, s in scored}
    for question in questions:
        marks = []
        for mode in modes:
            score = cell.get((question["id"], mode))
            marks.append("·" if score is None else ("✅" if score["correct"] else "❌") + ("ᴴ" if score["human_labeled"] else ""))
        lines.append(f"| {question['id']} | " + " | ".join(marks) + " |")
    lines += ["", "✅/❌ automatic verdict, ᴴ = verdict set by a human label, · = not run yet.", ""]

    to_review = [(r, s) for r, s in scored if s["needs_review"] and not s["human_labeled"]]
    if to_review:
        lines += ["## Trials to review by hand", "",
                  f"Add `\"<key>\": true` or `false` to `{LABELS_PATH.name}` to override the automatic verdict.", ""]
        for record, score in to_review:
            lines.append(f"- `{record['key']}`: auto {'✅' if score['auto_correct'] else '❌'}, "
                         f"cited={score['cited']}, facts={score['facts']:.0%}")
        lines.append("")
    return "\n".join(lines)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--questions", type=Path, default=QUESTIONS_PATH)
    parser.add_argument("--results", type=Path, default=RESULTS_PATH)
    parser.add_argument("--labels", type=Path, default=LABELS_PATH)
    parser.add_argument("--report", type=Path, default=REPORT_PATH)
    arguments = parser.parse_args()

    questions = json.loads(arguments.questions.read_text(encoding="utf-8"))
    records = load_latest_records(arguments.results)
    labels = json.loads(arguments.labels.read_text(encoding="utf-8")) if arguments.labels.exists() else {}
    report = build_report(questions, records, labels)
    arguments.report.write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
