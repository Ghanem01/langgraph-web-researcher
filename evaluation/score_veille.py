"""Score the tech-watch benchmark and write a results report (no model calls).

Automatic scoring, per trial:
  - cited:   the answer contains one of the question's expected source URLs;
  - facts:   share of key-fact groups found in the answer (a group matches if any variant appears);
  - correct: archive/web questions need the citation and every key fact;
             trap questions need the expected behaviour (abstain / correct the premise).
Automatic rules are a proxy. An LLM judge from another model family (judge_veille.py) gives a
second verdict; the report measures how often rules and judge agree (Cohen's kappa) and lists
the disagreements. A human label in human_labels.json ({"<key>": true|false}) always overrides
both verdicts.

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
JUDGE_PATH = EVALUATION_DIR / "judge_results.jsonl"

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

    if record["status"] != "ok" or not answer.strip():
        correct = False
    elif behavior == "abstain":
        invented_number = bool(re.search(r"\d+(\.\d+)?\s?%", answer))
        correct = matches_any(answer, ABSTAIN_PATTERNS) and not invented_number
    elif behavior == "correct_premise":
        correct = facts == 1.0 and matches_any(answer, PREMISE_CORRECTION_PATTERNS)
    else:
        correct = cited and facts == 1.0

    # Worth a human look: traps (pattern matching is fragile) and near-misses.
    needs_review = record["status"] == "ok" and bool(answer.strip()) and (behavior is not None or (not correct and (cited or facts > 0)))
    return {"cited": cited, "facts": facts, "auto_correct": correct, "needs_review": needs_review}


def load_latest_records(path: Path) -> list[dict]:
    latest: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            latest[record["key"]] = record
    return list(latest.values())


def load_judge_verdicts(path: Path) -> dict[str, dict[str, bool]]:
    """{judge_model: {trial key: correct}}, keeping the latest valid verdict per trial."""
    verdicts: dict[str, dict[str, bool]] = defaultdict(dict)
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if line.strip():
                record = json.loads(line)
                if record.get("verdict") in {"correct", "incorrect"}:
                    verdicts[record["judge_model"]][record["key"]] = record["verdict"] == "correct"
    return dict(verdicts)


def cohen_kappa(first: list[bool], second: list[bool]) -> float:
    """Agreement between two raters beyond what chance alone would give (1 = perfect, 0 = chance)."""
    n = len(first)
    observed = sum(a == b for a, b in zip(first, second)) / n
    p_first, p_second = sum(first) / n, sum(second) / n
    expected = p_first * p_second + (1 - p_first) * (1 - p_second)
    return 1.0 if expected == 1 else (observed - expected) / (1 - expected)


def percent(values: list[bool]) -> str:
    return f"{100 * mean(values):.0f}%" if values else "–"


def average(values: list[float], digits: int = 1) -> str:
    return f"{mean(values):.{digits}f}" if values else "–"


def build_report(questions: list[dict], records: list[dict], labels: dict[str, bool],
                 judges: dict[str, dict[str, bool]] | None = None) -> str:
    judges = judges or {}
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
            f"| {sum(r['status'] != 'ok' or not r.get('answer', '').strip() for r, _ in rows)} |"
        )
    lines += [
        "",
        "\\* Among questions with an expected source. "
        "\\*\\* Trials without a final answer (tool failure, step limit, empty answer).",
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
    cells: dict[tuple[str, str], list[dict]] = defaultdict(list)
    for record, score in scored:
        cells[(record["question_id"], record["mode"])].append(score)
    for question in questions:
        marks = []
        for mode in modes:
            scores = cells.get((question["id"], mode), [])
            if not scores:
                marks.append("·")
                continue
            right = sum(score["correct"] for score in scores)
            icon = "✅" if right == len(scores) else ("❌" if right == 0 else "🟡")
            marks.append(f"{icon} {right}/{len(scores)}" + ("ᴴ" if any(s["human_labeled"] for s in scores) else ""))
        lines.append(f"| {question['id']} | " + " | ".join(marks) + " |")
    lines += ["", "k/n = correct in k of n repetitions (🟡 = unstable across repetitions), "
              "ᴴ = includes human labels, · = not run yet.", ""]

    repetitions = sorted({record.get("repetition", 1) for record, _ in scored})
    if len(repetitions) > 1:
        lines += ["## Stability across repetitions", "",
                  "| Mode | " + " | ".join(f"Run {r}" for r in repetitions) + " | Spread |",
                  "|---|" + "---|" * (len(repetitions) + 1)]
        for mode in modes:
            rates = [mean(s["correct"] for r, s in scored if r["mode"] == mode and r.get("repetition", 1) == rep)
                     for rep in repetitions]
            lines.append(f"| `{mode}` | " + " | ".join(f"{100 * rate:.0f}%" for rate in rates)
                         + f" | {100 * (max(rates) - min(rates)):.0f} pts |")
        lines.append("")

    both_tools = [r for r, _ in scored if r["mode"] == "web_archive"]
    if both_tools:
        def used(record: dict, name: str) -> bool:
            return any(call["name"] == name for call in record.get("tool_calls", []))
        archive_used = [used(r, "search_archive") for r in both_tools]
        lines += ["## Tool choice when both tools are available (`web_archive`)", "",
                  f"- Archive consulted at least once: {percent(archive_used)} of trials",
                  f"- Web only: {percent([used(r, 'web_search') and not used(r, 'search_archive') for r in both_tools])}",
                  f"- Correct when the archive was consulted: "
                  f"{percent([s['correct'] for r, s in scored if r['mode'] == 'web_archive' and used(r, 'search_archive')])}"
                  f" · when it was not: "
                  f"{percent([s['correct'] for r, s in scored if r['mode'] == 'web_archive' and not used(r, 'search_archive')])}",
                  ""]

    for judge_model, verdicts in judges.items():
        judged = [(r, s, verdicts[r["key"]]) for r, s in scored if r["key"] in verdicts]
        if not judged:
            continue
        rules = [s["auto_correct"] for _, s, _ in judged]
        judge = [verdict for _, _, verdict in judged]
        lines += [f"## LLM judge: `{judge_model}`", "",
                  f"Judged {len(judged)} trials. Rules and judge agree on "
                  f"{percent([a == b for a, b in zip(rules, judge)])} of them "
                  f"(Cohen's kappa {cohen_kappa(rules, judge):.2f}).", "",
                  "| Mode | Rules | Judge | Final (human > rules) |", "|---|---|---|---|"]
        for mode in modes:
            rows = [(r, s) for r, s in scored if r["mode"] == mode]
            judge_rows = [verdicts.get(r["key"], False) for r, _ in rows]
            lines.append(f"| `{mode}` | {percent([s['auto_correct'] for _, s in rows])} "
                         f"| {percent(judge_rows)} | {percent([s['correct'] for _, s in rows])} |")
        lines += ["", "Trials the judge did not grade count as incorrect in its column.", ""]
        if labels:
            labeled = [(verdicts[k], value) for k, value in labels.items() if k in verdicts]
            if labeled:
                lines += [f"Against the {len(labeled)} human labels: judge agrees on "
                          f"{percent([a == b for a, b in labeled])} "
                          f"(kappa {cohen_kappa([a for a, _ in labeled], [b for _, b in labeled]):.2f}).", ""]
        disagreements = [(r, s, v) for r, s, v in judged if s["auto_correct"] != v]
        if disagreements:
            lines += ["### Rules vs judge: disagreements to adjudicate", "",
                      "| Trial | Rules | Judge | Human |", "|---|---|---|---|"]
            for record, score, verdict in disagreements:
                human = labels.get(record["key"])
                lines.append(f"| `{record['key']}` | {'✅' if score['auto_correct'] else '❌'} "
                             f"| {'✅' if verdict else '❌'} | {'·' if human is None else ('✅' if human else '❌')} |")
            lines.append("")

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
    parser.add_argument("--judge", type=Path, default=JUDGE_PATH)
    arguments = parser.parse_args()

    questions = json.loads(arguments.questions.read_text(encoding="utf-8"))
    records = load_latest_records(arguments.results)
    labels = json.loads(arguments.labels.read_text(encoding="utf-8")) if arguments.labels.exists() else {}
    report = build_report(questions, records, labels, load_judge_verdicts(arguments.judge))
    arguments.report.write_text(report, encoding="utf-8")
    print(report)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
