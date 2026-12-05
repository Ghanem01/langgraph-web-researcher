"""Run the tech-watch benchmark: same model, same questions, different tool modes.

Each trial is appended to a JSONL file as soon as it finishes, so the run can be
stopped at any time (or by the free-tier daily quota) and resumed later: trials
already recorded are skipped.

Examples (from the project root):
    python -m evaluation.run_veille_benchmark
    python -m evaluation.run_veille_benchmark --modes none web web_archive --reserve 5
"""

import argparse
import json
import os
import subprocess
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

from langchain_core.messages import AIMessage, ToolMessage
from langgraph.errors import GraphRecursionError
from openai import APIError, RateLimitError

from main import MAX_MODEL_CALLS, MODEL_NAME, TEMPERATURE, TOOL_MODES, run_agent, system_prompt

EVALUATION_DIR = Path(__file__).parent
QUESTIONS_PATH = EVALUATION_DIR / "veille_questions.json"
RESULTS_PATH = EVALUATION_DIR / "veille_results.jsonl"
RETRY_STATUSES = {"api_error"}  # Trials with these statuses are run again on the next invocation.


def free_requests_remaining() -> int | None:
    """Ask OpenRouter how many free-model requests are left today (this call is not a model request)."""
    request = Request(
        "https://openrouter.ai/api/v1/key",
        headers={"Authorization": f"Bearer {os.environ['OPENROUTER_API_KEY']}"},
    )
    try:
        with urlopen(request, timeout=20) as response:
            data = json.load(response)["data"]
        return data["free_model_daily_requests"]["remaining"]
    except Exception:
        return None  # Unknown: the runner continues and relies on the 429 error instead.


def git_commit() -> str:
    try:
        return subprocess.run(
            ["git", "describe", "--always", "--dirty"], capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def load_finished_keys(path: Path) -> set[str]:
    if not path.exists():
        return set()
    latest: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            record = json.loads(line)
            latest[record["key"]] = record["status"]
    return {key for key, status in latest.items() if status not in RETRY_STATUSES}


def redact(text: str) -> str:
    api_key = os.getenv("OPENROUTER_API_KEY", "")
    return text.replace(api_key, "[REDACTED]") if api_key else text


def run_trial(item: dict, mode: str) -> dict:
    """Run one question in one mode and measure what happened."""
    started = time.perf_counter()
    try:
        messages = run_agent(item["question"], tool_mode=mode)["messages"]
        status = None
    except GraphRecursionError:
        messages, status = [], "step_limit"
    latency = round(time.perf_counter() - started, 2)

    model_messages = [m for m in messages if isinstance(m, AIMessage)]
    tool_results = [m for m in messages if isinstance(m, ToolMessage)]
    tool_calls = [
        {"name": call["name"], "query": call["args"].get("query")}
        for m in model_messages for call in m.tool_calls
    ]
    final = next((m for m in reversed(model_messages) if not m.tool_calls), None)
    tool_errors = sum(
        isinstance(m.content, str) and m.content.startswith("SEARCH_ERROR:") for m in tool_results
    )
    usage = [m.usage_metadata or {} for m in model_messages]
    if status is None:
        status = "ok" if final else ("tool_error" if tool_errors else "no_final_answer")

    return {
        "status": status,
        "answer": str(final.content) if final else "",
        "tool_calls": tool_calls,
        "tool_errors": tool_errors,
        "model_calls": len(model_messages),
        "input_tokens": sum(u.get("input_tokens", 0) for u in usage),
        "output_tokens": sum(u.get("output_tokens", 0) for u in usage),
        "latency_seconds": latency,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--modes", nargs="+", default=["none", "web", "web_archive"], choices=sorted(TOOL_MODES))
    parser.add_argument("--repetitions", type=int, default=1)
    parser.add_argument("--questions", type=Path, default=QUESTIONS_PATH)
    parser.add_argument("--results", type=Path, default=RESULTS_PATH)
    parser.add_argument("--reserve", type=int, default=5,
                        help="Stop when fewer free requests than this remain (kept for manual tests).")
    parser.add_argument("--pause", type=float, default=3.0, help="Seconds to wait between trials.")
    arguments = parser.parse_args()

    questions = json.loads(arguments.questions.read_text(encoding="utf-8"))
    finished = load_finished_keys(arguments.results)
    run_config = {
        "model": MODEL_NAME,
        "temperature": TEMPERATURE,
        "max_model_calls": MAX_MODEL_CALLS,
        "git_commit": git_commit(),
    }

    # Question-major order: if the quota stops the run, every mode has been tried on the same questions.
    pending = [
        (item, mode, repetition)
        for repetition in range(1, arguments.repetitions + 1)
        for item in questions
        for mode in arguments.modes
        if f"{item['id']}|{mode}|{repetition}" not in finished
    ]
    print(f"{len(pending)} trials to run ({len(finished)} already recorded). Model: {MODEL_NAME}")

    for index, (item, mode, repetition) in enumerate(pending, start=1):
        remaining = free_requests_remaining()
        if remaining is not None and remaining < arguments.reserve + MAX_MODEL_CALLS:
            print(f"Stopping: {remaining} free requests left today (reserve {arguments.reserve}). "
                  "Re-run tomorrow to resume.")
            break

        key = f"{item['id']}|{mode}|{repetition}"
        try:
            measures = run_trial(item, mode)
        except RateLimitError:
            print("Stopping: OpenRouter rate limit reached. Re-run later to resume.")
            break
        except APIError as error:
            measures = {"status": "api_error", "error": redact(f"{type(error).__name__}: {error}")[:500]}

        record = {
            "key": key,
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "question_id": item["id"],
            "category": item["category"],
            "mode": mode,
            "repetition": repetition,
            **run_config,
            "system_prompt": system_prompt(mode),
            **measures,
        }
        with arguments.results.open("a", encoding="utf-8") as file:
            file.write(json.dumps(record, ensure_ascii=False) + "\n")

        tools_used = ",".join(call["name"] for call in measures.get("tool_calls", [])) or "-"
        print(f"[{index}/{len(pending)}] {key:45} {measures['status']:10} "
              f"calls={measures.get('model_calls', '?')} tools={tools_used} {measures.get('latency_seconds', '?')}s")
        time.sleep(arguments.pause)

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
