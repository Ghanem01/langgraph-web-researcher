# Tech-watch agent: a LangGraph agent and a reproducible evaluation protocol

An AI research assistant for technology watch, built with **LangGraph**. It answers questions about recent
AI work by searching the **web** and a curated **archive** of recent arXiv papers and AI news.

The point of the project is **measuring whether the agent's answers are right**, not just building it. It
asks which tools actually help. A pilot study runs the same model on the same 12 questions under four tool
setups, three times each. That gives 144 answers, graded by automatic rules, an LLM judge from another
model family, and a human.

> **Main finding.** Giving the agent *more* tools made it *worse*. With the archive alone, 83% of answers
> were correct. With the archive and web search together, only 58% were. Given both, the agent picked the
> web in 89% of trials and almost never searched the archive. It was correct 100% of the time when it did
> search the archive, and 53% of the time when it did not. The tools are fine: the problem is how the agent
> chooses between them.

## Results

Model: `nvidia/nemotron-3-ultra-550b-a55b:free` through OpenRouter, temperature 0, at most 4 model calls
per question. 12 questions × 4 setups × 3 repetitions = 144 trials.

| Setup | Tools | Correct | Source cited | Mean latency | Spread across repetitions |
|---|---|---|---|---|---|
| `none` | no tools | 8% | 9% | 26 s | 0 pts |
| `web` | web search | 56% | 55% | 40 s | 25 pts |
| **`archive`** | **archive search** | **83%** | **88%** | **22 s** | **0 pts** |
| `web_archive` | both | 58% | 67% | 42 s | 17 pts |

By question type:

| Setup | Archive questions (8) | Recent-web questions (2) | Trap questions (2) |
|---|---|---|---|
| `none` | 0% | 0% | 50% |
| `web` | 54% | 17% | 100% |
| `archive` | 100% | 0% | 100% |
| `web_archive` | 50% | 50% | 100% |

What the numbers say:

- **The archive answered every archive question, in all 3 runs.** Web search found some of the same papers,
  but less reliably. It also picked up wrong facts: an outdated LangGraph version from
  third-party pages, and a 2024 article given as recent news.
- **Tool choice is the weak point.** In the `web_archive` setup the agent consulted the archive in only
  11% of trials.
- **Web search makes answers unstable.** Even at temperature 0, the `web` setup's score varies by 25 points
  between runs, because search results and tool choices change. The archive setup did not vary at all.
- **No hallucinations on the traps.** Asked about a benchmark that does not exist, every setup declined
  instead of inventing results.

Full report, including results per question: [evaluation/veille_report.md](evaluation/veille_report.md).

## How the agent works

```mermaid
flowchart LR
    Q[Question] --> A[answer_question<br/>LLM]
    A -- tool calls --> T[tools]
    T -- results --> A
    A -- final answer --> E[End]
    T -. web_search .-> W[(DuckDuckGo)]
    T -. search_archive .-> S[(SQLite FTS5<br/>418 papers and articles)]
```

- **Graph** ([main.py](main.py)): a LangGraph `StateGraph` with a model node and a `ToolNode`. Each tool
  setup (`none`, `web`, `archive`, `web_archive`) binds a different set of tools and has its own system
  prompt. The prompt only names the tools that are actually available.
- **Harness rules:**
  - The agent may make at most 3 searches. The 4th model call has no tools bound and must give a final
    answer.
  - The graph stops early only if *every* tool call in the turn failed.
  - Each model call has a timeout. Temperature is 0.
- **Archive** ([news_store.py](news_store.py)): a SQLite database with full-text search (FTS5, BM25 ranking,
  stemming). Its content comes from the arXiv API (cs.AI, cs.CL, cs.MA, cs.SE papers on agents and LLMs,
  loaded with [arxiv_backfill.py](arxiv_backfill.py)) and from curated RSS feeds
  ([news_collector.py](news_collector.py)).
  The exact archive the benchmark ran against is versioned in the repository:
  `data/archive_snapshot_2026-12-05.db`.

## Evaluation protocol

| Step | File | What it does |
|---|---|---|
| 1. Questions | [veille_questions.json](evaluation/veille_questions.json) | 12 questions written and approved **before** any run. Each has an expected answer, expected sources, required key facts and a grading rubric. There are 8 archive questions, 2 recent-web questions and 2 traps (a fictional benchmark, a false premise). |
| 2. Run | [run_veille_benchmark.py](evaluation/run_veille_benchmark.py) | Runs every question in every setup. Each trial is written to a file as soon as it finishes, so a run can stop and resume. The run records the answer, tool calls, tokens, latency, model, temperature, prompt and code version (`git describe`). |
| 3. Rules | [score_veille.py](evaluation/score_veille.py) | Automatic scoring: the expected source must be cited and all key facts present, or the trap behaviour must be correct. |
| 4. LLM judge | [judge_veille.py](evaluation/judge_veille.py) | `google/gemma-4-31b-it`, from a different family than the evaluated model to limit self-preference, grades each answer against the rubric. It returns structured JSON. Judging all 144 answers cost $0.014. |
| 5. Human | [human_review.md](evaluation/human_review.md) | A human decides every case where the rules and the judge disagree (19), plus a random control sample of 10 cases where they agree. Human labels override both. |

**How the three graders compare**

- The rules and the judge agree on 87% of trials (Cohen's κ = 0.74).
- On the 29 trials a human reviewed, the judge agrees with the human on 83% (κ = 0.63).
- In the control sample, all three graders agreed 10 times out of 10.
- The rules are **too strict**: they miss correct answers that are worded differently, and citations given
  under another URL.
- The judge is **too lenient**: 4 of its 5 errors accepted a wrong source or a wrong date.
- So an unvalidated LLM judge would have overestimated the scores. The ranking of the setups is the same
  under all three graders.

## Problems found during the study

Most of these were only visible by reading the agent's outputs, not from the aggregate scores:

1. **"No results" counted as an error.** The search library raises an exception when a search finds
   nothing, and these were first counted as tool failures.
2. **Evidence thrown away.** One failed search ended the whole turn, even when earlier searches had found
   evidence.
3. **Searching without end.** Some trials searched until the step limit and never answered. A fixed search
   budget with a forced final answer fixed this.
4. **Hanging calls.** Model calls could hang for more than 10 minutes. Timeouts and limited retries fixed
   this.
5. **Fake tool calls.** In the no-tool setup, the agent wrote fake tool calls as text, because the shared
   prompt described tools it did not have. Each setup now has its own prompt.
6. **Truncated summaries.** The archive tool cut summaries to 500 characters, but the expected facts were
   further in. It now returns the full summary.
7. **Duplicate papers.** The same paper appeared under several version links (`v1`, `v2`). Links are now
   normalised.
8. **Empty answers.** In 8 trials the model returned an empty answer to the forced final call. The LLM judge
   detected this.

Trials from before these fixes are kept separately, in
[veille_results_pre_fix.jsonl](evaluation/veille_results_pre_fix.jsonl).

## Limits

This is a **pilot study**: it shows the protocol works, not the final numbers.

- **Small sample.** With 12 questions, a score has a margin of error of roughly ±28 points. Repetitions
  measure how stable each setup is, not how well the results generalise.
- **Questions favour the archive.** 8 of the 12 questions are about content that is in the archive.
- **Simple search.** The archive stores titles and summaries only, and searches by keyword, not by meaning
  (no embeddings).
- **One model.** Only one model was evaluated, and it was a free model on OpenRouter.

Next steps:

- more questions, written independently of the archive;
- routing between tools, or a prompt that says when to use the archive;
- search by meaning (embeddings);
- repeating the study with other models, including a model running on-premise for confidential data.

## Reproduce

Everything that produced the numbers above is in the repository: questions, raw trials, judge verdicts,
human labels, the archive snapshot, and the exact package versions (`requirements.lock`).

### With Docker

Create a `.env` file containing `OPENROUTER_API_KEY=...`. The key is passed to the container at run time;
it is never copied into the image.

```bash
docker compose build
docker compose run --rm tests        # unit tests (no API key, no network)
docker compose run --rm score        # rebuild evaluation/veille_report.md from the saved trials
docker compose run --rm agent        # chat with the agent (web search + archive)
docker compose run --rm benchmark --modes archive --repetitions 1 --results evaluation/rerun.jsonl
docker compose run --rm judge --judge-model google/gemma-4-31b-it
docker compose up api                # archive API on http://localhost:8000
```

In Docker, the agent and the benchmark use the archive snapshot. Write a re-run to a new results file:
the runner skips trials that are already in a results file.

### Locally

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.lock
export NEWS_DATABASE_PATH=data/archive_snapshot_2026-12-05.db
python -m unittest discover -s tests -t .
python -m evaluation.score_veille
python main.py                       # interactive agent
```

## Other components

- **News collector** ([news_collector.py](news_collector.py), [scheduler.py](scheduler.py)): collects recent
  AI stories from curated RSS feeds every day at 09:00 Europe/Paris and stores them in SQLite. Preview
  without saving: `python news_collector.py --days 1`. Save: add `--save-to-db`.
- **API** ([api.py](api.py)): a read-only FastAPI service over the archive. Endpoints: `/health`,
  `/api/stories`, `/api/stories/{id}`. Documentation at `/docs`.
- **Website** ([frontend/](frontend/)): a Next.js archive browser (`cd frontend && npm install && npm run dev`,
  then open http://localhost:3000).

## Project structure

```
main.py                  agent graph, tools, tool setups, harness rules
news_store.py            SQLite archive and full-text search
arxiv_backfill.py        loads recent arXiv papers into the archive
news_collector.py        RSS collector (with scheduler.py)
api.py, frontend/        archive API and website
evaluation/              questions, runner, rules, LLM judge, human review, results, report
data/                    archive snapshot used by the benchmark
tests/                   unit tests (34)
Dockerfile, compose.yaml reproducible environment
```
