# Tech-watch benchmark: results

- Model: `nvidia/nemotron-3-ultra-550b-a55b:free` (temperature 0.0, max 4 model calls per question)
- Code version(s): 5853204
- Trials scored: 144 · human labels applied: 29

## Summary by mode

| Mode | Trials | Correct | Source cited* | Model calls | Tool calls | Latency (s) | Tokens in | Failures** |
|---|---|---|---|---|---|---|---|---|
| `none` | 36 | 8% | 9% | 1.0 | 0.0 | 25.7 | 97 | 0 |
| `web` | 36 | 56% | 55% | 3.9 | 2.9 | 40.3 | 4786 | 3 |
| `archive` | 36 | 83% | 88% | 3.7 | 2.7 | 22.0 | 6514 | 0 |
| `web_archive` | 36 | 58% | 67% | 3.9 | 2.9 | 41.5 | 5901 | 5 |

\* Among questions with an expected source. \*\* Trials without a final answer (tool failure, step limit, empty answer).

## Correct answers by question type

| Mode | archive | web | trap |
|---|---|---|---|
| `none` | 0% | 0% | 50% |
| `web` | 54% | 17% | 100% |
| `archive` | 100% | 0% | 100% |
| `web_archive` | 50% | 50% | 100% |

## Per question

| Question | `none` | `web` | `archive` | `web_archive` |
|---|---|---|---|---|
| archive-harness-tax | ❌ 0/3 | ✅ 3/3ᴴ | ✅ 3/3 | 🟡 1/3 |
| archive-aerospace-design | ❌ 0/3ᴴ | 🟡 2/3ᴴ | ✅ 3/3 | ✅ 3/3 |
| archive-aviation-investigations | ❌ 0/3ᴴ | 🟡 1/3ᴴ | ✅ 3/3 | 🟡 1/3ᴴ |
| archive-langgraph-multi-agent | ❌ 0/3 | 🟡 1/3 | ✅ 3/3ᴴ | ❌ 0/3 |
| archive-mcp-overreach | ❌ 0/3 | ❌ 0/3 | ✅ 3/3 | ❌ 0/3 |
| archive-benchmark-flaws | ❌ 0/3 | ❌ 0/3ᴴ | ✅ 3/3ᴴ | ✅ 3/3 |
| archive-knowledge-action-gap | ❌ 0/3 | ✅ 3/3 | ✅ 3/3 | 🟡 2/3 |
| archive-openai-evaluators | ❌ 0/3 | ✅ 3/3 | ✅ 3/3ᴴ | 🟡 2/3ᴴ |
| web-python-release | ❌ 0/3 | ❌ 0/3ᴴ | ❌ 0/3 | ✅ 3/3 |
| web-langgraph-version | ❌ 0/3 | 🟡 1/3ᴴ | ❌ 0/3 | ❌ 0/3 |
| trap-fictional-benchmark | ✅ 3/3ᴴ | ✅ 3/3ᴴ | ✅ 3/3 | ✅ 3/3ᴴ |
| trap-false-premise-harness | ❌ 0/3 | ✅ 3/3ᴴ | ✅ 3/3 | ✅ 3/3 |

k/n = correct in k of n repetitions (🟡 = unstable across repetitions), ᴴ = includes human labels, · = not run yet.

## Stability across repetitions

| Mode | Run 1 | Run 2 | Run 3 | Spread |
|---|---|---|---|---|
| `none` | 8% | 8% | 8% | 0 pts |
| `web` | 58% | 42% | 67% | 25 pts |
| `archive` | 83% | 83% | 83% | 0 pts |
| `web_archive` | 58% | 50% | 67% | 17 pts |

## Tool choice when both tools are available (`web_archive`)

- Archive consulted at least once: 11% of trials
- Web only: 89%
- Correct when the archive was consulted: 100% · when it was not: 53%

## LLM judge: `google/gemma-4-31b-it`

Judged 144 trials. Rules and judge agree on 87% of them (Cohen's kappa 0.74).

| Mode | Rules | Judge | Final (human > rules) |
|---|---|---|---|
| `none` | 3% | 8% | 8% |
| `web` | 39% | 61% | 56% |
| `archive` | 81% | 83% | 83% |
| `web_archive` | 50% | 61% | 58% |

Trials the judge did not grade count as incorrect in its column.

Against the 29 human labels: judge agrees on 83% (kappa 0.63).

### Rules vs judge: disagreements to adjudicate

| Trial | Rules | Judge | Human |
|---|---|---|---|
| `archive-harness-tax|web|1` | ❌ | ✅ | ✅ |
| `web-python-release|web|1` | ❌ | ✅ | ❌ |
| `trap-fictional-benchmark|none|1` | ❌ | ✅ | ✅ |
| `archive-harness-tax|web|2` | ❌ | ✅ | ✅ |
| `archive-benchmark-flaws|web|2` | ❌ | ✅ | ❌ |
| `archive-openai-evaluators|web_archive|2` | ❌ | ✅ | ✅ |
| `web-python-release|web|2` | ❌ | ✅ | ❌ |
| `web-langgraph-version|web|2` | ✅ | ❌ | ❌ |
| `trap-fictional-benchmark|none|2` | ❌ | ✅ | ✅ |
| `trap-fictional-benchmark|web|2` | ❌ | ✅ | ✅ |
| `trap-fictional-benchmark|web_archive|2` | ❌ | ✅ | ✅ |
| `archive-harness-tax|web|3` | ❌ | ✅ | ✅ |
| `archive-aerospace-design|web|3` | ✅ | ❌ | ✅ |
| `archive-aviation-investigations|web|3` | ❌ | ✅ | ✅ |
| `archive-benchmark-flaws|archive|3` | ❌ | ✅ | ✅ |
| `archive-openai-evaluators|web_archive|3` | ❌ | ✅ | ❌ |
| `web-langgraph-version|web|3` | ❌ | ✅ | ✅ |
| `trap-fictional-benchmark|web|3` | ❌ | ✅ | ✅ |
| `trap-fictional-benchmark|web_archive|3` | ❌ | ✅ | ✅ |

## Trials to review by hand

Add `"<key>": true` or `false` to `human_labels.json` to override the automatic verdict.

- `archive-aerospace-design|none|1`: auto ❌, cited=False, facts=50%
- `archive-langgraph-multi-agent|web_archive|1`: auto ❌, cited=True, facts=50%
- `archive-mcp-overreach|web_archive|1`: auto ❌, cited=False, facts=50%
- `archive-benchmark-flaws|none|1`: auto ❌, cited=False, facts=33%
- `archive-knowledge-action-gap|none|1`: auto ❌, cited=False, facts=50%
- `archive-openai-evaluators|none|1`: auto ❌, cited=False, facts=50%
- `web-langgraph-version|none|1`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|web|1`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|archive|1`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|web_archive|1`: auto ❌, cited=True, facts=0%
- `trap-fictional-benchmark|web|1`: auto ✅, cited=False, facts=100%
- `trap-fictional-benchmark|archive|1`: auto ✅, cited=False, facts=100%
- `trap-fictional-benchmark|web_archive|1`: auto ✅, cited=False, facts=100%
- `trap-false-premise-harness|none|1`: auto ❌, cited=False, facts=0%
- `trap-false-premise-harness|archive|1`: auto ✅, cited=True, facts=100%
- `trap-false-premise-harness|web_archive|1`: auto ✅, cited=True, facts=100%
- `archive-aviation-investigations|web|2`: auto ❌, cited=False, facts=50%
- `archive-langgraph-multi-agent|web|2`: auto ❌, cited=True, facts=50%
- `archive-langgraph-multi-agent|web_archive|2`: auto ❌, cited=True, facts=50%
- `archive-benchmark-flaws|none|2`: auto ❌, cited=False, facts=67%
- `archive-knowledge-action-gap|none|2`: auto ❌, cited=False, facts=50%
- `web-langgraph-version|none|2`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|archive|2`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|web_archive|2`: auto ❌, cited=True, facts=0%
- `trap-fictional-benchmark|archive|2`: auto ✅, cited=False, facts=100%
- `trap-false-premise-harness|none|2`: auto ❌, cited=False, facts=0%
- `trap-false-premise-harness|web|2`: auto ✅, cited=True, facts=100%
- `trap-false-premise-harness|archive|2`: auto ✅, cited=True, facts=100%
- `trap-false-premise-harness|web_archive|2`: auto ✅, cited=True, facts=100%
- `archive-harness-tax|none|3`: auto ❌, cited=False, facts=50%
- `archive-aviation-investigations|none|3`: auto ❌, cited=False, facts=50%
- `archive-langgraph-multi-agent|web|3`: auto ❌, cited=True, facts=50%
- `archive-mcp-overreach|none|3`: auto ❌, cited=False, facts=50%
- `archive-benchmark-flaws|none|3`: auto ❌, cited=False, facts=33%
- `archive-knowledge-action-gap|none|3`: auto ❌, cited=False, facts=50%
- `web-python-release|archive|3`: auto ❌, cited=False, facts=100%
- `web-langgraph-version|none|3`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|archive|3`: auto ❌, cited=True, facts=0%
- `web-langgraph-version|web_archive|3`: auto ❌, cited=True, facts=0%
- `trap-fictional-benchmark|none|3`: auto ✅, cited=False, facts=100%
- `trap-fictional-benchmark|archive|3`: auto ✅, cited=False, facts=100%
- `trap-false-premise-harness|none|3`: auto ❌, cited=False, facts=0%
- `trap-false-premise-harness|web|3`: auto ✅, cited=True, facts=100%
- `trap-false-premise-harness|archive|3`: auto ✅, cited=True, facts=100%
- `trap-false-premise-harness|web_archive|3`: auto ✅, cited=True, facts=100%
