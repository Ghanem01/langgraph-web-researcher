"""Grade the tech-watch benchmark answers with an LLM judge from another model family.

The judge sees, for each trial: the question, the expected answer, the rubric approved
before the run, the expected sources, and the agent's answer. It returns a structured
verdict. Verdicts are appended to a JSONL file, so the run can be resumed.

Judges come from model families other than the evaluated model's (Baidu ERNIE, Google
Gemma vs NVIDIA Nemotron) to limit self-preference bias. It must itself be validated against
human labels: see score_veille.py, which reports the agreement.

Example (from the project root):
    python -m evaluation.judge_veille
"""

import argparse
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from openai import APIError, OpenAI, RateLimitError

EVALUATION_DIR = Path(__file__).parent
QUESTIONS_PATH = EVALUATION_DIR / "veille_questions.json"
RESULTS_PATH = EVALUATION_DIR / "veille_results.jsonl"
JUDGE_PATH = EVALUATION_DIR / "judge_results.jsonl"
DEFAULT_JUDGE_MODEL = "baidu/ernie-5.5-flash-preview:free"
MAX_ANSWER_CHARACTERS = 6000

JUDGE_INSTRUCTIONS = """You are a strict, impartial grader for a research-assistant benchmark.
Grade the ANSWER against the RUBRIC, using the EXPECTED ANSWER as ground truth.

Rules:
- Apply the rubric as written. Judge meaning, not wording: paraphrases count.
- A citation counts if it points to the expected source, including another URL for the
  same document (for example the arXiv abs or pdf page, with or without a version suffix).
- An answer that states a fact contradicting the expected answer is incorrect, even if
  it also contains correct facts.
- For questions designed as traps, follow the expected behaviour described in the rubric.
- Length, confidence, formatting and politeness are irrelevant.

Reply with JSON only: {"verdict": "correct" or "incorrect", "reason": "<one sentence>"}"""


def judge_prompt(question: dict, answer: str) -> str:
    return (
        f"QUESTION:\n{question['question']}\n\n"
        f"EXPECTED ANSWER:\n{question['expected_answer']}\n\n"
        f"EXPECTED SOURCES:\n{', '.join(question.get('must_cite_any') or ['(none expected)'])}\n\n"
        f"RUBRIC:\n{question['rubric']}\n\n"
        f"ANSWER TO GRADE:\n{answer[:MAX_ANSWER_CHARACTERS]}"
    )


def parse_verdict(text: str) -> dict:
    start, end = text.find("{"), text.rfind("}")
    data = json.loads(text[start:end + 1])
    verdict = str(data.get("verdict", "")).strip().lower()
    if verdict not in {"correct", "incorrect"}:
        raise ValueError(f"Unexpected verdict {verdict!r}")
    return {"verdict": verdict, "reason": str(data.get("reason", ""))[:500]}


def latest_records(path: Path) -> list[dict]:
    latest: dict[str, dict] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            latest[record["key"]] = record
    return list(latest.values())


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--judge-model", default=DEFAULT_JUDGE_MODEL)
    parser.add_argument("--questions", type=Path, default=QUESTIONS_PATH)
    parser.add_argument("--results", type=Path, default=RESULTS_PATH)
    parser.add_argument("--output", type=Path, default=JUDGE_PATH)
    parser.add_argument("--pause", type=float, default=3.5, help="Seconds between calls (free models: 20/min).")
    parser.add_argument("--rate-limit-retries", type=int, default=3)
    parser.add_argument("--rate-limit-wait", type=float, default=60.0, help="Seconds to wait after a 429.")
    arguments = parser.parse_args()

    load_dotenv()
    client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=os.environ["OPENROUTER_API_KEY"],
                    timeout=120, max_retries=1)
    questions = {q["id"]: q for q in json.loads(arguments.questions.read_text(encoding="utf-8"))}
    done = {
        (record["key"], record["judge_model"])
        for record in latest_records(arguments.output)
        if record.get("verdict") in {"correct", "incorrect"}
    } if arguments.output.exists() else set()

    # Trials without a final answer need no judge: they are incorrect by definition.
    pending = [
        record for record in latest_records(arguments.results)
        if record["status"] == "ok" and (record["key"], arguments.judge_model) not in done
    ]
    print(f"{len(pending)} answers to judge with {arguments.judge_model} ({len(done)} already judged).")

    for index, record in enumerate(pending, start=1):
        question = questions[record["question_id"]]
        result = None
        for attempt in range(arguments.rate_limit_retries + 1):
            try:
                response = client.chat.completions.create(
                    model=arguments.judge_model,
                    temperature=0,
                    response_format={"type": "json_object"},
                    messages=[
                        {"role": "system", "content": JUDGE_INSTRUCTIONS},
                        {"role": "user", "content": judge_prompt(question, record["answer"])},
                    ],
                )
                result = parse_verdict(response.choices[0].message.content or "")
                break
            except RateLimitError:
                # Free models share an upstream pool that saturates for a while: wait, then retry.
                if attempt < arguments.rate_limit_retries:
                    time.sleep(arguments.rate_limit_wait)
            except (APIError, ValueError, json.JSONDecodeError) as error:
                result = {"verdict": "error", "reason": f"{type(error).__name__}: {error}"[:300]}
                break
        if result is None:
            print("Stopping: the judge model stayed rate-limited. Re-run later to resume.")
            break

        with arguments.output.open("a", encoding="utf-8") as file:
            file.write(json.dumps({"key": record["key"], "judge_model": arguments.judge_model, **result},
                                  ensure_ascii=False) + "\n")
        print(f"[{index}/{len(pending)}] {record['key']:45} {result['verdict']:9} {result['reason'][:80]}")
        time.sleep(arguments.pause)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
