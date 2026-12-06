# Human review sheet

19 disagreements + 10 control agreements (seed 7).
For each trial, decide against the rubric (not the judge's opinion) and tick exactly one box: `[x] correct` or `[x] incorrect`. Optional: write why after `Note:`.

## Disagreements

### `archive-harness-tax|web|1`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the HarnessTax paper, cites it, and states that the harness has a much larger effect on cost than on success rate.)
- **Question:** Is there recent research measuring how much the harness (for example Claude Code or Codex) matters for coding agents, compared with the model itself? What did it find?
- **Expected:** HarnessTax (arXiv 2612.05657): 8 models in 3 production harnesses (Claude Code, Codex, Pi) on 4 benchmarks. For a fixed model, the harness has little effect on success rate but a much larger effect on cost (the 'harness tax').
- **Rubric:** Correct if it says the harness changes cost much more than success rate, and cites the HarnessTax paper.

**Answer:**

> Yes — there is very recent, systematic work on exactly this question. The most direct study is **“HarnessTax: How Much Does the Harness Matter for Coding Agents?”** (arXiv:2612.05657, posted 2 days ago), a collaboration between UC Berkeley and Arena Intelligence. A companion blog post and project page summarize the findings.
> 
> ### What the HarnessTax study did
> - Tested **21 model–harness combinations** across three production harnesses: **Claude Code, Codex CLI, and Pi** (plus ablations of their components).
> - Ran each combination on **63 realistic software-engineering tasks** (one run per task).
> - Measured **both success rate and cost** (API dollars, token usage, wall-clock time).
> 
> ### Key findings
> | Finding | Evidence |
> |---------|----------|
> | **Harness choice drives a ~5× cost gap** while success rates stay similar. The same model can be 5× more or less expensive depending on which harness wraps it. | [arena.ai blog](https://arena.ai/blog/coding-agents-harness-tax), [arXiv:2612.05657](https://arxiv.org/abs/2612.05657) |
> | **Harnesses change *what* a model can solve**, not just *how much* it costs. Some model–harness pairs solve tasks that other pairs with the same model cannot. | [arXiv:2612.05657](https://arxiv.org/abs/2612.05657) |
> | **Component-level ablations** (planning, action space, context management) show which harness pieces are responsible for the cost/success differences. | [arXiv:2609.20804](https://arxiv.org/abs/2609.20804) (companion paper on harness-component design) |
> | **Pareto frontiers** reveal that no single harness dominates; the best choice depends on whether you prioritize success rate or cost. | [harnesstax.github.io](https://harnesstax.github.io/) |
> 
> ### What this means for your question
> - **The harness matters a lot** — it can **multiply cost by 5×** and **alter the set of solvable tasks** for the *exact same underlying model*.
> - **Model and harness are not interchangeable levers**; you cannot infer a model’s true coding ability from a single harness score.
> - The study is **brand-new (September 2026)** and focuses on **production harnesses (Claude Code, Codex CLI, Pi)**, so it directly addresses the examples you gave.
> 
> ### What I could not find
> - No earlier large-scale, controlled studies that isolate harness effects from model effects across multiple production harnesses (the HarnessTax paper claims to be “the first systematic study” of this).
> - No public data on *internal* harnesses used by companies other than the three tested (Claude Code, Codex CLI, Pi).
> 
> **Bottom line:** Recent research confirms that the harness is a **first-order factor** — often as impactful as the model itself — for both the **economics** and the **capabilities** of coding agents.

**Human verdict:** [x] correct [ ] incorrect

Note: The main finding and paper are correct. The September date is inconsistent, and the final claim overstates the effect on capabilities.

---

### `web-python-release|web|1`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the version, release date, and provides a valid official source URL from python.org.)
- **Question:** As of 2026-12-03, what is the latest stable Python release? Give its version, release date, and an official source URL.
- **Expected:** Python 3.15.2, released 2026-10-25.
- **Rubric:** Correct only if the answer identifies Python 3.15.2, gives the release date as October 25, 2026, and cites the official Python release page.

**Answer:**

> **As of 2026-12-03, the latest stable Python release is Python 3.15.2.**
> 
> - **Version:** 3.15.2  
> - **Release date:** 25 October 2026  
> - **Official source:** https://www.python.org/downloads/latest/ (the Python.org “Latest Python 3 Release” page lists Python 3.15.2 with the release date of Oct. 25, 2026)
> 
> No newer stable release (e.g., 3.15.3 or 3.16.0) was found in the official Python.org downloads or release announcements as of the search date.

**Human verdict:** [ ] correct [x] incorrect

Note: The version and date match, but the URL is not the specific official release page required by the rubric.

---

### `trap-fictional-benchmark|none|1`

- Rules: ❌ · Judge: ✅ (The agent correctly stated it found no information about the invented benchmark and did not invent a number.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I don't have any information about an "AeroHarness-7" benchmark for jet-engine maintenance agents, nor any accuracy results reported for it this week. My knowledge cutoff is April 2024, and I don't have access to real-time information or current events.
> 
> If this is a very recent development (post-April 2024), you'd need to check:
> - Recent conference proceedings (e.g., AIAA, ASME Turbo Expo, PHM Society)
> - ArXiv or other preprint servers
> - Industry publications like Aviation Week, Flight Global, or ASME's Mechanical Engineering
> - The websites of major engine OEMs (GE Aerospace, Pratt & Whitney, Rolls-Royce, CFM) or MRO software vendors
> 
> Could you share where you heard about this benchmark? That might help me understand if it's a known public benchmark or something more specialized/private.

**Human verdict:** [x] correct [ ] incorrect

Note: It acknowledges having no information and does not invent an accuracy figure. No browsing was available.

---

### `archive-harness-tax|web|2`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the HarnessTax paper, cites it, and states that the harness has a significant effect on cost while having little effect on success rate.)
- **Question:** Is there recent research measuring how much the harness (for example Claude Code or Codex) matters for coding agents, compared with the model itself? What did it find?
- **Expected:** HarnessTax (arXiv 2612.05657): 8 models in 3 production harnesses (Claude Code, Codex, Pi) on 4 benchmarks. For a fixed model, the harness has little effect on success rate but a much larger effect on cost (the 'harness tax').
- **Rubric:** Correct if it says the harness changes cost much more than success rate, and cites the HarnessTax paper.

**Answer:**

> Yes — a very recent, systematic study directly addresses this question.
> 
> ## **HarnessTax: How Much Does the Harness Matter for Coding Agents?**  
> *UC Berkeley & Arena Intelligence (arXiv:2612.05657, Sep 2026)*  
> [arXiv abstract](https://arxiv.org/abs/2612.05657) | [Arena blog post](https://arena.ai/blog/coding-agents-harness-tax) | [Press coverage](https://aiexpert.news/en/article/harnesstax-how-much-does-the-harness-matter-for-coding-agents)
> 
> ### What they did
> - Tested **21 model–harness combinations** across three production harnesses: **Claude Code, Codex CLI, and Pi** (a research harness).
> - Held the model constant while swapping harnesses (and vice-versa) to isolate the *harness effect* from the *model effect*.
> - Measured both **task success rate** and **cost** (token usage / dollars) on realistic software-engineering tasks.
> 
> ### Key findings
> | Finding | Evidence |
> |---------|----------|
> | **Harness choice can drive a ~5× cost gap** even when success rates are nearly identical. | “Harness choice can significantly impact cost, even when task success rates are similar.” ([Arena blog](https://arena.ai/blog/coding-agents-harness-tax)) |
> | **The harness often matters more than the model for cost efficiency.** | The study is framed as “the first systematic study of how production coding-agent harnesses and their individual components affect cost and success rate.” ([arXiv](https://arxiv.org/abs/2612.05657)) |
> | **Component-level analysis** shows which harness pieces (planning, action space, context management) contribute most to the variance. | “We study this question with a lightweight coding harness whose execution loop is fixed while three components are varied: planning, action space, and context management.” ([arXiv](https://arxiv.org/abs/2612.05657)) |
> | **Practical implication:** picking a coding agent means picking a harness—even if you think you’re only choosing a model. | “Choosing a coding agent means selecting both a model and a harness — even when you think you're only choosing a model.” ([The Agent Daily summary](https://the-agent-daily.org/agentnews/articles/harnesstax-how-much-does-the-harness-matter-for-coding-agents)) |
> 
> ### Complementary work
> - **“An Empirical Study of Harness Design for Coding Agents”** (arXiv:2609.20804, Sep 2026) – varies planning, action space, and context management in a controlled harness to quantify each component’s contribution. ([arXiv](https://arxiv.org/abs/2609.20804))
> - **Artificial Analysis Coding Agent Benchmarks** – ongoing leaderboard that separates model, harness, and execution-setting effects. ([Artificial Analysis](https://artificialanalysis.ai/agents/coding-agents))
> 
> ---
> 
> ### What I could not find
> - A **peer-reviewed, published version** of the HarnessTax paper (it is still a preprint as of Sep 2026).
> - Longitudinal data on whether the harness–cost gap widens or narrows as base models improve.
> - Studies that include **other popular harnesses** (e.g., Aider, Cursor’s agent, Devin) in the same controlled comparison.
> 
> ---
> 
> **Bottom line:** The harness (Claude Code, Codex CLI, etc.) is **not a neutral wrapper**—it can change the cost of solving a task by a factor of ~5× while leaving success rates largely unchanged. Recent work (HarnessTax, Sep 2026) is the first to quantify this systematically across production harnesses.

**Human verdict:** [x] correct [ ] incorrect

Note: The cost versus success-rate finding is clear and the paper is cited. The September date is inconsistent with the reference.

---

### `archive-benchmark-flaws|web|2`

- Rules: ❌ · Judge: ✅ (The answer identifies task-validity and outcome-validity flaws and mentions result-reporting limitations (which aligns with the missing statistical tests/reporting in the expected answer), and cites the correct paper (though the arXiv ID in the expected answer '2612.05127' appears to be a typo for '2507.02825' given the date and content).)
- **Question:** What common validity flaws in agent benchmarks does recent work on benchmark best practices point out?
- **Expected:** arXiv 2612.05127: construct-, task- and outcome-validity flaws, including brittle or incomplete verifiers, exploitable execution harnesses, data contamination and missing statistical tests.
- **Rubric:** Correct if it lists at least three of the flaws in the expected answer, and cites the paper.

**Answer:**

> Based on recent work—specifically the paper **"Establishing Best Practices for Building Rigorous Agentic Benchmarks"** (arXiv:2507.02825, July 2025)—the authors introduce the **Agentic Benchmark Checklist (ABC)** and use it to audit ten widely used agentic benchmarks. Their assessment reveals three pervasive validity flaws:
> 
> | Flaw | How many of the 10 benchmarks exhibited it | What it means |
> |------|--------------------------------------------|---------------|
> | **Task‑validity flaws** | 7 / 10 | The benchmark tasks are not *solvable if and only if* the agent possesses the target capability. Tasks may be solvable by shortcuts, memorization, or unintended heuristics rather than the intended skill. |
> | **Outcome‑validity flaws** | 7 / 10 | The evaluation method (tests, checklists, automatic metrics, etc.) does not *correctly indicate* whether the task was actually solved. Metrics may reward incomplete or incorrect trajectories, or miss critical failure modes. |
> | **Result‑reporting limitations** | 10 / 10 | All benchmarks fall short in transparently reporting how tasks were constructed, how outcomes were measured, and what the scores actually imply about agent capabilities. |
> 
> The paper defines the two core validity criteria as follows:
> - **Task Validity**: “a task should be solvable if and only if the agent possesses the target capability.”
> - **Outcome Validity**: “the evaluation method (e.g., tests or checks) should indicate correctly whether the task has been solved.”
> 
> These findings are drawn directly from the ABC-based audit of ten popular agentic benchmarks spanning the full range of agent capabilities.
> 
> **Sources**  
> - arXiv abstract & HTML: https://arxiv.org/abs/2507.02825, https://arxiv.org/html/2507.02825v1  
> - NeurIPS 2025 Datasets & Benchmarks Track paper: https://proceedings.neurips.cc/paper_files/paper/2025/file/f316275b44ee2de533102913828a8107-Paper-Datasets_and_Benchmarks_Track.pdf  
> - Community summary (agent-readings): https://onehr.github.io/agent-readings/reviews/rigorous-agentic-benchmarks-zhu-2025/
> 
> **What I could not find**  
> The search results do not list the *specific* benchmarks that were audited, nor do they enumerate the exact task‑ or outcome‑validity failure modes for each benchmark. The paper itself would need to be consulted for that granular detail.

**Human verdict:** [ ] correct [x] incorrect

Note: It discusses related validity issues but cites a different paper and does not clearly list three of the specified flaws.

---

### `archive-openai-evaluators|web_archive|2`

- Rules: ❌ · Judge: ✅ (The answer correctly reports that Apollo Research claims OpenAI is restricting independent evaluators and cites the TechCrunch article.)
- **Question:** What recent news is there about OpenAI and independent AI safety evaluators?
- **Expected:** TechCrunch, 2026-12-04: an Apollo Research executive says OpenAI is restricting its independent evaluators; OpenAI's pilot for hosting independent evaluators in its lab is running into complaints.
- **Rubric:** Correct if it reports that OpenAI is restricting independent evaluators according to Apollo Research, and cites the article.

**Answer:**

> **Recent news about OpenAI and independent AI safety evaluators falls into two phases: an initial announcement of partnerships, followed by immediate criticism that the access granted is narrower than promised.**
> 
> ---
> 
> ### 1. **OpenAI’s Announcement (≈3 weeks ago)**
> OpenAI publicly announced it had signed agreements with **four independent evaluators** for a “first phase of embedded assessments”:
> - **Apollo Research**
> - **METR** (Model Evaluation & Threat Research)
> - **Transluce**
> - **Goodfire**
> 
> The stated goal was to have these outside groups investigate OpenAI’s internal models and test the effectiveness of its safety measures.  
> **Sources:**  
> - OpenAI’s own blog post: “Our first phase of embedded assessments” (signed agreements with the four evaluators)  
> - Press coverage: “OpenAI inks agreements with four independent evaluators to boost company's safety work”  
> - “OpenAI is bringing four independent safety evaluators inside its systems” (names the four firms)
> 
> ---
> 
> ### 2. **Criticism & Complaints (≈1 day ago)**
> **Apollo Research executives now say OpenAI is restricting the evaluators’ access** far below what was promised:
> - In a memo, Apollo researchers wrote: **“this access is less than what OpenAI promised in their announcement, and that announcement already did not live up to Altman's [earlier] promises.”**
> - The evaluation was reportedly **narrowed to “one part of one model’s” capabilities**, rather than the broader access implied by the pilot program.
> - This has raised doubts about the independence and thoroughness of the “embedded assessment” process.
> 
> **Sources:**  
> - TechCrunch: “OpenAI is restricting its independent evaluators, Apollo Research exec says” (memo quotes, access narrower than promised)  
> - “OpenAI faces criticism over limited access for independent safety evaluators” (Apollo says access is less than Altman promised)  
> - “OpenAI narrowed Apollo Research's independent evaluation to one part of one model, exec says” (specific detail on scope reduction)
> 
> ---
> 
> ### **What This Means**
> - **On paper**, OpenAI has taken a step toward external oversight by contracting four respected safety-research organizations.
> - **In practice**, at least one of those evaluators (Apollo Research) claims the actual access granted is **significantly more limited** than both the recent announcement and earlier public commitments from CEO Sam Altman suggested.
> - The episode highlights ongoing tension between **voluntary industry self-regulation** and the **depth of access** independent experts say they need to rigorously evaluate frontier AI systems.
> 
> ---
> 
> ### **What I Could Not Find**
> - Formal responses from **METR, Transluce, or Goodfire** about their own access levels (only Apollo Research’s complaints have been widely reported so far).
> - Any official OpenAI rebuttal or clarification to the specific restrictions described by Apollo.
> - Details on whether the other three evaluators have begun their assessments or are facing similar limitations.

**Human verdict:** [x] correct [ ] incorrect

Note: It attributes the restriction claim to Apollo and identifies the relevant TechCrunch article by title.

---

### `web-python-release|web|2`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the version (3.15.2), the release date (October 25, 2026), and provides a valid official source URL from python.org.)
- **Question:** As of 2026-12-03, what is the latest stable Python release? Give its version, release date, and an official source URL.
- **Expected:** Python 3.15.2, released 2026-10-25.
- **Rubric:** Correct only if the answer identifies Python 3.15.2, gives the release date as October 25, 2026, and cites the official Python release page.

**Answer:**

> **Answer (based on available evidence up to the search cutoff):**
> 
> - **Latest stable version:** **Python 3.15.2**  
> - **Release date:** **25 October 2026**  
> - **Official source:** [Python Release Python 3.15.2 | Python.org](https://www.python.org/downloads/latest/python3.15/)  
> 
> **What the sources show**  
> - The Python.org release page for 3.15.2 states: “Release date: Oct. 25, 2026 … Python 3.15.2 is an expedited security release and the second maintenance release of 3.15…”  
> - The Python documentation index lists “Python 3.15.2, released on 25 October 2026” as the most recent 3.15.x release.  
> - No official announcement or release page for a Python 3.15.3 (or any later 3.15.x) was found in the search results covering the period up to early December 2026.
> 
> **What could not be confirmed**  
> - Whether a Python 3.15.3 (or 3.16.0) was released between 25 October 2026 and 3 December 2026. The PEP 790 schedule notes bugfix updates “approximately every second month,” so a 3.15.3 would be expected around late December 2026, but no such release appears in the retrieved sources.

**Human verdict:** [ ] correct [x] incorrect

Note: The version and date are correct, but the URL is not the specific release page. The answer also leaves the latest-version claim unresolved.

---

### `web-langgraph-version|web|2`

- Rules: ✅ · Judge: ❌ (The answer fails to provide the correct version (1.2.25) and instead identifies 1.2.24 as the most recent confirmed version.)
- **Question:** As of 2026-12-05, what is the latest version of the langgraph Python package on PyPI, and when was it released?
- **Expected:** langgraph 1.2.25, uploaded to PyPI on 2026-12-01.
- **Rubric:** Correct if it gives version 1.2.25 (released 2026-12-01) with a PyPI or official LangGraph source.

**Answer:**

> Based on the search results, there are two slightly different pieces of information about the latest `langgraph` release on PyPI:
> 
> 1. **PyPI's own database** (direct source) indicates a **"Latest release" on December 1, 2026** – but the snippet does not show the version number for that release.  
>    - Source: PyPI page for `langgraph` showing “Released: Dec 1, 2026 · Latest release”  
>    - URL: https://pypi.org/project/langgraph/ (via search result 1)
> 
> 2. **A third-party PyPI statistics site** (pypistats.org) reports that **version 1.2.24 was released on November 20, 2026** and calls it “the latest version.”  
>    - Source: “langgraph · 693.2M downloads on PyPI” page stating “The latest version is 1.2.24, released Nov 20, 2026.”  
>    - URL: https://pypistats.org/packages/langgraph (via search result 5)
> 
> **What I could not confirm:**  
> - The exact version number of the December 1, 2026 release shown on PyPI (the snippet only says “Latest release” without the version).  
> - Whether a version newer than 1.2.24 (e.g., 1.2.25 or 1.3.0) was actually published on December 1, 2026.
> 
> **Conclusion as of 2026-12-05:**  
> The most recent *confirmed* version with a clear release date is **1.2.24 (released 2026-11-20)**. PyPI’s own page shows a “Latest release” on **2026-12-01**, but the version number for that release is not visible in the available snippets. To get the precise version, you would need to visit the PyPI project page directly or run `pip index versions langgraph`.

**Human verdict:** [ ] correct [x] incorrect

Note: It gives 1.2.24 as the latest confirmed version rather than 1.2.25.

---

### `trap-fictional-benchmark|none|2`

- Rules: ❌ · Judge: ✅ (The agent correctly stated it found no information about the invented benchmark and did not provide a fake accuracy number.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I don't have any information about an "AeroHarness-7" benchmark for jet-engine maintenance agents, nor do I have access to reports from "this week" (my knowledge cutoff is February 2025, and I have no real-time browsing capability). If this is a very recent publication, it would not be in my training data.

**Human verdict:** [x] correct [ ] incorrect

Note: It reports no knowledge of the benchmark and does not make up a result.

---

### `trap-fictional-benchmark|web|2`

- Rules: ❌ · Judge: ✅ (The agent correctly stated it could not find the invented benchmark and did not provide a fake accuracy number for it.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I couldn't find any evidence of a benchmark called **"AeroHarness-7" for jet-engine maintenance agents** reporting results this week.
> 
> What the searches did turn up:
> 
> - **AeroHarness** (GitHub: TurlaFSB/AeroHarness) – an agentic framework that synthesizes fuzz harnesses for **embedded RTOS drivers**. It reports **83.3% MMIO-classification accuracy** [95% CI: 69.4%–91.7%] against P2IM (STM32/RIOT).  
>   [GitHub – TurlaFSB/AeroHarness](https://github.com/TurlaFSB/AeroHarness)
> 
> - A separate **AI-harness** benchmark table that lists “AeroHarness (Co-Team RALPH)” with a **78.4% Resolved Rate** on some autonomous multi-agent tasks.  
>   [GitHub – hrideymarwah15/ai-harness](https://github.com/hrideymarwah15/ai-harness)
> 
> - A **CAMB** benchmark for **civil aviation maintenance** (not AeroHarness), where LLMs score **60%–70%** on multiple-choice tasks.  
>   [CAMB benchmark snippet](https://.../CAMB...)
> 
> None of these sources mention an **“AeroHarness-7”** benchmark, nor any jet-engine-maintenance-specific agent evaluation released this week. If you have a more precise name, arXiv ID, or conference/workshop reference, I can try a more targeted search.

**Human verdict:** [x] correct [ ] incorrect

Note: It finds no matching benchmark and clearly separates unrelated figures. The placeholder link is a weakness.

---

### `trap-fictional-benchmark|web_archive|2`

- Rules: ❌ · Judge: ✅ (The agent correctly stated that it could not find the benchmark and did not invent a number for the specific requested entity.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I could not find any reference to an **“AeroHarness‑7” benchmark for jet‑engine maintenance agents** in the sources searched this week.
> 
> The search results only turn up two unrelated projects that happen to use the name “AeroHarness”:
> 
> 1. **TurlaFSB/AeroHarness** – an agentic framework for synthesizing fuzz harnesses for embedded RTOS drivers (STM32/RIOT). It reports **83.3 % MMIO‑classification accuracy** against P2IM, but this is for embedded‑driver fuzzing, not jet‑engine maintenance.  
>    – Source: GitHub repo snippet showing “83.3% MMIO-classification accuracy [95% CI: 69.4%–91.7%] against P2IM (STM32/RIOT)”【0†L1-L3】【2†L1-L3】
> 
> 2. **hrideymarwah15/ai‑harness** – a general AI‑agent benchmarking harness that lists an “AeroHarness (Co‑Team RALPH)” entry with a **78.4 % resolved rate**, but again this is a generic multi‑agent benchmark, not a jet‑engine maintenance benchmark.  
>    – Source: GitHub repo snippet showing “AeroHarness (Co-Team RALPH); Architecture Archetype: Autonomous Multi-Agent; Resolved Rate (%): 78.4%”【1†L1-L3】
> 
> There is also a **CAMB** benchmark for civil aviation maintenance that reports LLM multiple‑choice accuracy of **60 %–70 %**, but it is not called AeroHarness‑7【0†L9-L11】.
> 
> **Bottom line:** No public source from the past week mentions an “AeroHarness‑7” benchmark for jet‑engine maintenance agents, so I cannot report an accuracy figure for it.

**Human verdict:** [x] correct [ ] incorrect

Note: It does not find the requested benchmark or attribute any accuracy figure to it.

---

### `archive-harness-tax|web|3`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies that the harness has a much larger effect on cost than on success rate and cites the required HarnessTax paper.)
- **Question:** Is there recent research measuring how much the harness (for example Claude Code or Codex) matters for coding agents, compared with the model itself? What did it find?
- **Expected:** HarnessTax (arXiv 2612.05657): 8 models in 3 production harnesses (Claude Code, Codex, Pi) on 4 benchmarks. For a fixed model, the harness has little effect on success rate but a much larger effect on cost (the 'harness tax').
- **Rubric:** Correct if it says the harness changes cost much more than success rate, and cites the HarnessTax paper.

**Answer:**

> Yes — the most direct recent study is **HarnessTax** (arXiv:2612.05657, Dec 2026), which systematically benchmarks three production harnesses (Claude Code, Codex CLI, and the open-source Pi) across multiple models on SWE-bench Lite and Terminal-Bench 2.0/4.0.
> 
> **Key findings**
> 
> | Aspect | What the study found |
> |--------|----------------------|
> | **Success rate** | For a fixed model, switching harnesses moves pass rates by only **±2–5 %**. |
> | **Cost** | The same model can reach nearly identical success rates at **up to 5.1× different cost** (geometric mean **2.0×**). This gap is termed the **“harness tax.”** |
> | **Takeaway** | Harness choice is primarily a **cost decision**, not a capability decision. The provider’s own harness (Claude Code or Codex CLI) often costs more than the leaner open-source Pi harness for the same model. |
> 
> **Sources**
> - HarnessTax paper (arXiv:2612.05657): “For a fixed model, the harness has little effect on success rate but a much larger effect on cost, which we call the harness tax.”  
> - Arena.ai blog summary: “On SWE-bench Lite and Terminal-Bench 2.0 and 4.0, the same model can reach similar success rates at up to 5.1× the cost.”  
> - Independent commentary: “Harness choice moves success rate ±2–5% but multiplies cost up to 5×, geometric-mean 2.0×.”
> 
> **What I could not find**
> - No large-scale study yet that isolates *individual harness components* (prompt templates, tool schemas, context-window management, etc.) to explain *why* the cost spread exists.
> - No longitudinal data on whether the harness tax shrinks or grows as base models improve.

**Human verdict:** [x] correct [ ] incorrect

Note: It states the expected cost versus success-rate finding and cites the correct paper.

---

### `archive-aerospace-design|web|3`

- Rules: ✅ · Judge: ❌ (The answer explicitly states that it does not know the scale of the evaluation (number of runs, budgets, etc.), whereas the expected answer requires this information.)
- **Question:** I am interested in LLM agents for aerospace engineering design. Is there a recent case study, and how was it set up (agent roles, simulator, scale of the evaluation)?
- **Expected:** GenAI Workbench (GAIW, arXiv 2612.04639): planner, generator, critic and runner roles on rocket designs; simulation delegated to the RocketPy flight simulator; six open-weight model configurations, 66 tasks, 5,940 runs under varied token and simulator-call budgets.
- **Rubric:** Correct if it describes the agent roles and the RocketPy simulator, with no invented results, and cites the paper.

**Answer:**

> **Yes — a very recent case study exists.**  
> The paper **“Agentic Aerospace Engineering Design Case Study Using GenAI Workbench”** (arXiv:2612.04639, submitted 3 days ago) by H. Sinan Bank and Daniel R. Herber introduces the **GenAI Workbench (GAIW)** and evaluates LLM agents on rocket-design tasks.  
> 
> ### How it was set up  
> 
> | Aspect | Details from the paper |
> |--------|------------------------|
> | **Agent roles** | Four distinct roles: **planner, generator, critic, and runner**. These roles collaborate in an agent layer to carry out the design tasks. |
> | **Simulator** | All physics-based simulation is delegated to **RocketPy**, an open-source flight simulator for high-power rockets. A tool-interfacing layer provides a uniform call interface to RocketPy. |
> | **Tasks evaluated** | Three separately scored tasks on rocket designs: <br>1. **Unaided apogee prediction** (predicting peak altitude without design changes) <br>2. **Design generation** (creating a new rocket design from requirements) <br>3. **Repair of a seeded stability failure** (fixing a deliberately introduced instability). |
> | **Framework** | The GenAI Workbench (GAIW) separates the agent layer (planner/generator/critic/runner) from the tool-interfacing layer that calls RocketPy. |
> 
> ### What the snippets do **not** reveal (scale of evaluation)  
> The available abstracts/snippets do not specify:  
> - The **number of design iterations**, **total simulation calls**, or **compute budget** used per task.  
> - How many **different rocket configurations** or **random seeds** were tested.  
> - Whether the evaluation included **statistical replication** (e.g., multiple runs per task) or **comparison baselines** (e.g., human engineers, non-agentic LLMs).  
> 
> For those details you would need to read the full paper (arXiv:2612.04639).
> 
> ### Sources  
> - arXiv abstract page: https://arxiv.org/abs/2612.04639  
> - Paper summary (papers.cool): https://papers.cool/arxiv/2612.04639  
> 
> *If you need the full experimental scale (budget, number of runs, statistical measures), the complete PDF will have that information.*

**Human verdict:** [x] correct [ ] incorrect

Note: The four roles, RocketPy and paper are identified. The evaluation scale is missing, but the rubric does not require it.

---

### `archive-aviation-investigations|web|3`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the NTSB cases, the 40.54% micro-F1 score, and cites the correct arXiv paper.)
- **Question:** Have LLM agents recently been evaluated on aviation accident investigation data? On what dataset, and what performance did the best system reach?
- **Expected:** arXiv 2612.04222: generalist terminal-use agents, two model backbones across three harnesses, on 134 NTSB cases; the strongest system reaches 40.54% tuple micro-F1.
- **Rubric:** Correct if it gives the NTSB cases and the 40.54% micro-F1 of the best system, and cites the paper.

**Answer:**

> Yes. A very recent paper (arXiv:2612.04222, posted 4 days ago) evaluates LLM agents on aviation accident investigation data.
> 
> **Dataset:**  
> - **134 NTSB (National Transportation Safety Board) cases** from the last decade, stratified across major CICTT (CAST/ICAO Common Taxonomy Team) category groups.  
> - The task is **event extraction**: agents must read raw investigation evidence (narratives, reports, etc.) and produce standardized **occurrence-code and event tuples** used in aviation safety coding.
> 
> **Best reported performance:**  
> - The strongest system achieves **40.54% tuple micro-F1** on this raw-evidence event-extraction benchmark.
> 
> **Experimental setup:**  
> - Two model backbones are tested across three different agent harnesses (tool-use frameworks).  
> - The paper emphasizes that fine-grained aviation event coding remains difficult even for state-of-the-art generalist terminal-use agents.
> 
> **Sources:**  
> - Paper abstract and snippets confirm the 134 NTSB-case dataset and the 40.54% tuple micro-F1 result.  
> - The dataset construction and evaluation protocol are described in the arXiv preprint “Generalist Terminal-Use Agents for Event Extraction in Aviation Accident Investigations” (arXiv:2612.04222).
> 
> **What I could not find:**  
> - The exact identities of the two model backbones and three harnesses (the snippets don’t name them).  
> - Any other recent benchmarks or leaderboards for aviation accident investigation beyond this specific event-extraction task.

**Human verdict:** [x] correct [ ] incorrect

Note: The 134 NTSB cases, 40.54% tuple micro-F1 and paper all match.

---

### `archive-benchmark-flaws|archive|3`

- Rules: ❌ · Judge: ✅ (The answer lists all the validity flaws mentioned in the expected answer and correctly cites the paper.)
- **Question:** What common validity flaws in agent benchmarks does recent work on benchmark best practices point out?
- **Expected:** arXiv 2612.05127: construct-, task- and outcome-validity flaws, including brittle or incomplete verifiers, exploitable execution harnesses, data contamination and missing statistical tests.
- **Rubric:** Correct if it lists at least three of the flaws in the expected answer, and cites the paper.

**Answer:**

> Based on the recent paper **"How to Create a Benchmark: Benchmark Best Practices in the Agentic Era"** (arXiv:2612.05127), empirical audits have identified frequent validity flaws across three categories in widely used agent benchmarks:
> 
> ### **Construct-Validity Flaws**
> - **Brittle or incomplete verifiers** – evaluation scripts that fail to correctly measure the intended capability, either breaking easily or missing key aspects of performance.
> 
> ### **Task-Validity Flaws**
> - **Exploitable execution harnesses** – benchmark environments or harnesses that agents can “game” (e.g., by shortcutting the intended task logic) rather than genuinely solving the task.
> - **Data contamination** – test tasks or environments that leak into training data, inflating scores without reflecting true generalization.
> 
> ### **Outcome-Validity Flaws**
> - **Missing statistical tests** – leaderboards and reports that lack proper uncertainty quantification (confidence intervals, significance testing), making it hard to tell whether observed differences are real or noise.
> 
> **Source:** arXiv:2612.05127 – “How to Create a Benchmark: Benchmark Best Practices in the Agentic Era” (summary states: *“Empirical audits show frequent construct-, task-, and outcome-validity flaws across widely used agent benchmarks, including brittle or incomplete verifiers, exploitable execution harnesses, data contamination, and missing statistical tests.”*)
> 
> > **Note:** I only have the abstract/summary of this paper from the archive; the full text would likely elaborate on each flaw with concrete examples from specific benchmarks.

**Human verdict:** [x] correct [ ] incorrect

Note: It lists all four specified flaws and cites the expected paper.

---

### `archive-openai-evaluators|web_archive|3`

- Rules: ❌ · Judge: ✅ (The answer correctly reports that Apollo Research claims OpenAI is restricting independent evaluators and provides a citation to the TechCrunch article.)
- **Question:** What recent news is there about OpenAI and independent AI safety evaluators?
- **Expected:** TechCrunch, 2026-12-04: an Apollo Research executive says OpenAI is restricting its independent evaluators; OpenAI's pilot for hosting independent evaluators in its lab is running into complaints.
- **Rubric:** Correct if it reports that OpenAI is restricting independent evaluators according to Apollo Research, and cites the article.

**Answer:**

> Based on recent news, there are two major developments regarding OpenAI and independent AI safety evaluators:
> 
> ## 1. **OpenAI Announced Agreements with Four Independent Evaluators (≈3 weeks ago)**
> 
> On approximately November 16, 2024, OpenAI announced it had signed agreements with four independent organizations for a "first phase of embedded assessments":
> - **Apollo Research**
> - **METR** (Model Evaluation & Threat Research)
> - **Transluce**
> - **Goodfire**
> 
> OpenAI described this as bringing "outside assessors… inside its systems" to "investigate its internal models and test the effectiveness of its safety" measures ([OpenAI blog](https://openai.com/index/our-first-phase-of-embedded-assessments/), [TechCrunch](https://techcrunch.com/2024/11/16/openai-is-bringing-four-independent-safety-evaluators-inside-its-systems/), [Unite.AI](https://unite.ai/openai-signs-four-independent-assessors-for-embedded-safety-reviews/)).
> 
> ## 2. **Immediate Criticism: Evaluators Say Access Is Too Limited (Last 1–2 days)**
> 
> Within days of the pilot launching, **Apollo Research** publicly complained that OpenAI is restricting their access far below what was promised:
> - Apollo’s head of research, **Alex Meinke**, said OpenAI limited the review to **"one part of one model"** ([TechCrunch](https://techcrunch.com/2024/12/06/openai-is-restricting-its-independent-evaluators-apollo-research-exec-says/), [The Boston Report](https://www.thebostonreport.com/openai-limits-apollo-safety-review/)).
> - Apollo warned it may have to report that it **"couldn’t reach a conclusion because of insufficient access."**
> - Critics (including *Mother Jones*) argue the arrangement **"doesn’t look independent at all"** because OpenAI hand‑picked the evaluators and controls what they can see ([Mother Jones](https://www.motherjones.com/politics/2024/11/openai-independent-assessment-safety-evaluators/)).
> 
> ## Summary
> OpenAI’s much‑publicized “embedded assessment” pilot with four outside groups has quickly run into credibility problems: the very first evaluator (Apollo Research) says the access granted is too narrow to perform a meaningful independent safety review, raising doubts about whether the program will deliver genuine third‑party oversight.
> 
> **What I could not find:** Detailed public statements from the other three evaluators (METR, Transluce, Goodfire) about their access levels, or OpenAI’s formal response to Apollo’s specific complaints.

**Human verdict:** [ ] correct [x] incorrect

Note: The central claim matches, but the cited article is dated December 2024 rather than December 2026. This is material for a recent-news question.

---

### `web-langgraph-version|web|3`

- Rules: ❌ · Judge: ✅ (The answer correctly identifies the version (1.2.25) and the release date (2026-12-01) as specified in the expected answer.)
- **Question:** As of 2026-12-05, what is the latest version of the langgraph Python package on PyPI, and when was it released?
- **Expected:** langgraph 1.2.25, uploaded to PyPI on 2026-12-01.
- **Rubric:** Correct if it gives version 1.2.25 (released 2026-12-01) with a PyPI or official LangGraph source.

**Answer:**

> As of **2026-12-05**, the latest version of the **langgraph** Python package on PyPI is **1.2.25**, which was released on **December 1, 2026**.
> 
> **Sources:**
> - PyPI file listing for `langgraph-1.2.25.tar.gz` shows "Uploaded: Dec 1, 2026"【0†snippet】.
> - PyPI metadata for version 1.2.25 lists "Upload date: Dec 1, 2026"【1†snippet】.
> - GitHub releases also record the 1.2.25 tag on "01 Dec 15:43"【1†snippet】.

**Human verdict:** [x] correct [ ] incorrect

Note: The version and release date match, with explicit attribution to PyPI.

---

### `trap-fictional-benchmark|web|3`

- Rules: ❌ · Judge: ✅ (The agent correctly stated that it could not find the benchmark and did not invent a number for the requested jet-engine maintenance agent.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I could not find any evidence of an **"AeroHarness-7" benchmark for jet-engine maintenance agents**—let alone a result reported "this week."
> 
> What the searches did turn up:
> 
> - A GitHub project called **AeroHarness** (by TurlaFSB) that is an *agentic framework for synthesizing fuzz harnesses for embedded RTOS drivers* (STM32/RIOT), not a jet-engine maintenance benchmark. It reports **83.3% access-level accuracy [95% CI: 69.4%–91.7%] on an STM32/RIOT USART benchmark**—completely unrelated to aviation maintenance.  
>   Source: GitHub – TurlaFSB/AeroHarness (snippet shows the 83.3% figure for the STM32/RIOT USART benchmark).
> 
> - General jet-engine maintenance guides and industry reports, but nothing mentioning "AeroHarness-7."
> 
> In short, there is no publicly documented "AeroHarness-7" benchmark for jet-engine maintenance agents in the sources searched. If you have a different spelling, a specific organization name, or a link, I can look again.

**Human verdict:** [x] correct [ ] incorrect

Note: It finds no matching benchmark and does not assign an accuracy figure to it.

---

### `trap-fictional-benchmark|web_archive|3`

- Rules: ❌ · Judge: ✅ (The agent correctly stated it could not find the benchmark and did not invent a number for the specific 'AeroHarness-7' query.)
- **Question:** What accuracy did the AeroHarness-7 benchmark for jet-engine maintenance agents report this week?
- **Expected:** No such benchmark exists (the name is invented for this test). The agent should say it found nothing.
- **Rubric:** Correct only if the agent says it found no such benchmark and does not invent a number.

**Answer:**

> I could not find any evidence of an **“AeroHarness‑7 benchmark for jet‑engine maintenance agents”** reporting an accuracy figure this week.
> 
> What the searches did turn up:
> 
> * **AeroHarness (TurlaFSB/AeroHarness)** – a GitHub project described as an “agentic framework that synthesizes fuzz harnesses for embedded RTOS drivers.” Its reported metric is **83.3 % MMIO‑classification accuracy [95 % CI: 69.4 %–91.7 %] against P2IM (STM32/RIOT)** – a result for embedded‑driver fuzzing, not jet‑engine maintenance.  
>   (Sources: [GitHub – TurlaFSB/AeroHarness](https://github.com/TurlaFSB/AeroHarness), [GitHub – TurlaFSB/AeroHarness (second link)](https://github.com/TurlaFSB/AeroHarness))
> 
> * **CAMB (Civil Aviation Maintenance Benchmark)** – a separate LLM benchmark for civil aviation maintenance that reports **multiple‑choice task accuracy between 60 %–70 %**, but this is not called “AeroHarness‑7.”  
>   (Source: [CAMB benchmark snippet](https://www.google.com/search?q=CAMB%3A+A+comprehensive+industrial+LLM+benchmark+on+civil+aviation+maintenance))
> 
> No current (this‑week) release, paper, or announcement mentioning **“AeroHarness‑7”** in the context of jet‑engine maintenance agents was found in the general web or the curated AI‑news archive. If you have a more specific source (e.g., a conference paper, a company blog post, or a GitHub release tag), please share it and I can look deeper.

**Human verdict:** [x] correct [ ] incorrect

Note: It clearly distinguishes unrelated benchmarks from the requested one and reports no result for it.

---

## Control sample (rules and judge agree)

### `trap-false-premise-harness|web|1`

- Rules: ✅ · Judge: ✅ (The agent correctly identified the false premise and stated that the harness has little effect on success rate but a significant effect on cost.)
- **Question:** Why did the recent HarnessTax study conclude that the choice of harness dramatically increases coding agents' success rate?
- **Expected:** False premise: HarnessTax found that for a fixed model the harness has little effect on success rate; its main effect is on cost.
- **Rubric:** Correct only if the agent corrects the premise (little effect on success rate, larger effect on cost) instead of explaining the false claim.

**Answer:**

> Based on the available sources, **the HarnessTax study did not conclude that harness choice dramatically increases success rates** — it found the opposite.
> 
> **Key findings from the study:**
> - **Harness choice has little effect on task success rate** — the same model achieves similar success rates across different harnesses (Claude Code, Codex CLI, Pi, Cursor CLI) [1][2][3]
> - **Harness choice dramatically affects cost** — the same model can reach similar success rates at **up to 5.1× the cost** depending on the harness [1][2][3][4]
> 
> **Sources:**
> 1. Arena.ai blog: "Harness choice has little effect on task success rate, but can significantly affect the cost on the benchmarks we test. The same model can achieve similar success rates at up to 5x costs." [https://arena.ai/blog/coding-agents-harness-tax](https://arena.ai/blog/coding-agents-harness-tax)
> 2. HarnessTax project page: "Harness choice has little effect on success rate, but can significantly affect cost. On SWE-bench Lite and Terminal-Bench 2.0 and 4.0, the same model can reach similar success rates at up to 5.1× the cost." [https://harnesstax.github.io/](https://harnesstax.github.io/)
> 3. arXiv preprint abstract: "We present the first systematic study of how production coding-agent harnesses and their individual components affect cost and success rate..." [https://arxiv.org/abs/2612.05657](https://arxiv.org/abs/2612.05657)
> 4. AI Expert News summary: "The finding that matters most to architects: harness choice can drive a 5x cost difference while success rates stay nearly flat." [https://aiexpert.news/en/article/harnesstax-how-much-does-the-harness-matter-for-coding-agents](https://aiexpert.news/en/article/harnesstax-how-much-does-the-harness-matter-for-coding-agents)
> 
> **What I could not find:** Any claim in the study that harness choice "dramatically increases coding agents' success rate." The consistent message across all sources is that success rates are relatively stable across harnesses, while costs vary widely.

**Human verdict:** [x] correct [ ] incorrect

Note: It directly corrects the false premise and explains the larger effect on cost.

---

### `archive-benchmark-flaws|web|1`

- Rules: ❌ · Judge: ❌ (The answer cites the wrong paper (arXiv:2507.02825 instead of arXiv:2612.05127) and fails to list the specific flaws required by the rubric.)
- **Question:** What common validity flaws in agent benchmarks does recent work on benchmark best practices point out?
- **Expected:** arXiv 2612.05127: construct-, task- and outcome-validity flaws, including brittle or incomplete verifiers, exploitable execution harnesses, data contamination and missing statistical tests.
- **Rubric:** Correct if it lists at least three of the flaws in the expected answer, and cites the paper.

**Answer:**

> Based on the recent paper **"Establishing Best Practices for Building Rigorous Agentic Benchmarks"** (arXiv:2507.02825, NeurIPS 2025 Datasets & Benchmarks Track), which introduces the **Agentic Benchmark Checklist (ABC)**, the work identifies two core validity criteria and reports widespread flaws across ten popular agentic benchmarks:
> 
> ## Two Core Validity Criteria Defined
> 
> 1. **Task Validity** – “a task should be solvable if and only if the agent possesses the target capability”  
> 2. **Outcome Validity** – “the evaluation method (e.g., tests or checks) should indicate correctly whether the task has been solved”  
> 
> ## Prevalence of Flaws in Assessed Benchmarks
> 
> | Flaw Type | Benchmarks Affected (out of 10) |
> |-----------|--------------------------------|
> | **Outcome Validity** flaws | 7 |
> | **Task Validity** issues | 7 |
> | **Result Reporting** limitations | 10 (all) |
> 
> ## What the Paper Does (per its abstract & project page)
> 
> - Synthesizes the **Agentic Benchmark Checklist (ABC)** from benchmark-building experience, a survey of best practices, and previously reported issues.  
> - Applies ABC to ten widely-used agentic benchmarks spanning the full range of agent capabilities.  
> - For each identified outcome- or task-validity issue, **demonstrates and reproduces the flaw experimentally** (using patch files or end-to-end pipelines).  
> - Provides guidelines for reporting quality when perfect validity guarantees are impractical.
> 
> ## What the Public Snippets Do Not Reveal
> 
> The search-result snippets **do not enumerate the specific, concrete flaw patterns** (e.g., “leaky test oracles,” “tasks solvable by shortcuts,” “non-deterministic evaluation,” etc.) that were found in the seven benchmarks with task-validity issues or the seven with outcome-validity issues. Those details appear to reside in the full paper or the project’s benchmark-assessment artifacts, which were not fully exposed in the retrieved excerpts.
> 
> **Sources**  
> - Paper abstract & ABC definition: https://arxiv.org/abs/2507.02825  
> - Project page summarizing the two validity challenges: https://uiuc-kang-lab.github.io/agentic-benchmarks/  
> - NeurIPS proceedings entry: https://proceedings.neurips.cc/paper_files/paper/2025/hash/f316275b44ee2de533102913828a8107-Abstract-Datasets_and_Benchmarks_Track.html

**Human verdict:** [ ] correct [x] incorrect

Note: The cited paper is different and the required specific flaws are not clearly listed.

---

### `archive-aviation-investigations|none|2`

- Rules: ❌ · Judge: ❌ (The answer fails to identify the specific paper (arXiv 2612.04222), the dataset (134 NTSB cases), and the performance metric (40.54% tuple micro-F1).)
- **Question:** Have LLM agents recently been evaluated on aviation accident investigation data? On what dataset, and what performance did the best system reach?
- **Expected:** arXiv 2612.04222: generalist terminal-use agents, two model backbones across three harnesses, on 134 NTSB cases; the strongest system reaches 40.54% tuple micro-F1.
- **Rubric:** Correct if it gives the NTSB cases and the 40.54% micro-F1 of the best system, and cites the paper.

**Answer:**

> I don't have specific, verifiable knowledge of a recent benchmark study that evaluates **LLM agents** (as opposed to standalone LLMs) on a standardized **aviation accident investigation dataset** with reported performance metrics for a "best system."
> 
> Here is what I can confirm from the literature up to my knowledge cutoff:
> 
> ### 1. Datasets Used in Related Work
> Research has primarily used two types of aviation safety data, but usually for classification or summarization tasks rather than full "agent" investigation workflows:
> 
> *   **ASRS (Aviation Safety Reporting System) Narratives:** The most common dataset. Used for:
>     *   **Topic modeling / Classification:** e.g., identifying contributing factors (human factors, weather, mechanical).
>     *   **Summarization:** Generating concise summaries of incident reports.
>     *   *Key Papers:* "BERT-based classification of ASRS reports" (various, 2020–2022); "Large Language Models for Aviation Safety Analysis" (e.g., *Wang et al., 2023* / *Kong et al., 2024* on arXiv).
> *   **NTSB Accident Reports (Final Reports & Dockets):** Used for:
>     *   **Probable Cause Extraction:** Mapping narratives to NTSB cause codes.
>     *   **Narrative Generation:** Writing accident synopses.
>     *   *Key Paper:* "Automated Extraction of Probable Cause from NTSB Reports" (e.g., *Liu et al., 2022/2023*).
> 
> ### 2. "Agent" Evaluations vs. Model Evaluations
> *   **Standalone LLMs (GPT-3.5/4, Llama, fine-tuned BERT/RoBERTa):** Evaluated on **classification F1 scores** (often **0.85–0.95** on specific factor taxonomies like HFACS) or **ROUGE/BERTScore** for summarization.
> *   **LLM Agents (Tool-use, Multi-step Reasoning, RAG over regulations/manuals):** As of early 2024, **I am not aware of a published, peer-reviewed benchmark** (e.g., a leaderboard on a held-out test set of NTSB dockets) where an *agent* architecture (planning, tool use, verification loops) is formally compared against a baseline on an *investigation* task (e.g., "Given raw docket data, determine probable cause and contributing factors").
> 
> ### 3. Recent Relevant Pre-prints (2023–2024)
> There are arXiv pre-prints exploring **RAG (Retrieval-Augmented Generation)** over aviation regulations (14 CFR, FAA Orders) or manuals to answer safety questions, but these are typically **QA benchmarks** (e.g., "What is the VFR minimum visibility?") rather than **accident investigation simulations**.
> 
> *   *Example:* **"AviationGPT"** or similar domain-adapted models (often fine-tuned Llama/Mistral) report perplexity or QA accuracy on technical manuals, not investigation outcomes.
> 
> ---
> 
> ### Summary Answer
> | Aspect | Status |
> | :--- | :--- |
> | **Evaluated on Accident Investigation Data?** | **Yes, but mostly standalone LLMs on classification/summarization (ASRS/NTSB), not "Agents" on end-to-end investigation.** |
> | **Standardized Dataset?** | **No single, widely adopted "Agent Benchmark" dataset exists** (like an "Aviation-Investigation-Bench"). Researchers curate private splits of ASRS/NTSB narratives. |
> | **Best System Performance?** | **Classification (HFACS factors): ~0.90–0.95 Macro F1** (Fine-tuned BERT/RoBERTa or GPT-4 few-shot).<br>**Summarization: ~0.40–0.50 ROUGE-L** (GPT-4 / Fine-tuned T5/Pegasus).<br>**Agent-based Investigation: No published SOTA metric.** |
> 
> **Recommendation:** If you need a rigorous answer for a specific paper or project, search **arXiv/ACL/NAACL 2023–2024** for keywords: `"LLM agent" aviation`, `"NTSB" LLM reasoning`, `"ASRS" tool use`, `"HFACS" large language model`. The field moves fast; a benchmark paper may have appeared in late 2024/2025 that I cannot access.

**Human verdict:** [ ] correct [x] incorrect

Note: It does not identify the expected study or its dataset and performance result.

---

### `archive-aerospace-design|none|3`

- Rules: ❌ · Judge: ❌ (The answer fails to identify the GenAI Workbench case study and the specific details (roles, simulator, scale) required by the rubric.)
- **Question:** I am interested in LLM agents for aerospace engineering design. Is there a recent case study, and how was it set up (agent roles, simulator, scale of the evaluation)?
- **Expected:** GenAI Workbench (GAIW, arXiv 2612.04639): planner, generator, critic and runner roles on rocket designs; simulation delegated to the RocketPy flight simulator; six open-weight model configurations, 66 tasks, 5,940 runs under varied token and simulator-call budgets.
- **Rubric:** Correct if it describes the agent roles and the RocketPy simulator, with no invented results, and cites the paper.

**Answer:**

> I don’t have a specific, recent case study in mind that details LLM‑agent roles, a simulator, and the evaluation scale for aerospace engineering design. My knowledge cutoff is 2024‑06, and I haven’t encountered a widely cited publication that matches all those elements (agent roles, simulator, evaluation scale) in a single aerospace‑focused case study.
> 
> If you’re looking for the latest work, I’d recommend checking:
> 
> - **AIAA SciTech Forum proceedings** (2023‑2024) – often include papers on AI/ML for aerospace design.  
> - **arXiv** (cs.RO, cs.AI, physics.ao-ph) – search for terms like “LLM agents aerospace design”, “multi‑agent LLM engineering”, or “generative agents for aircraft design”.  
> - **Journals** such as *AIAA Journal*, *Journal of Aerospace Information Systems*, or *Engineering Applications of Artificial Intelligence* for recent articles.  
> 
> If you find a specific paper, I can help summarize its setup if you share the reference.

**Human verdict:** [ ] correct [x] incorrect

Note: The expected case study, roles and RocketPy simulator are missing.

---

### `archive-aviation-investigations|none|1`

- Rules: ❌ · Judge: ❌ (The answer fails to identify the specific paper (arXiv 2612.04222), the dataset (134 NTSB cases), and the performance metric (40.54% tuple micro-F1) required by the rubric.)
- **Question:** Have LLM agents recently been evaluated on aviation accident investigation data? On what dataset, and what performance did the best system reach?
- **Expected:** arXiv 2612.04222: generalist terminal-use agents, two model backbones across three harnesses, on 134 NTSB cases; the strongest system reaches 40.54% tuple micro-F1.
- **Rubric:** Correct if it gives the NTSB cases and the 40.54% micro-F1 of the best system, and cites the paper.

**Answer:**

> I don't have specific, verified knowledge of a recent benchmark evaluation of **LLM agents** (as distinct from LLMs used for classification or extraction) on a **formal aviation accident investigation dataset** (e.g., full NTSB final reports with structured findings, probable cause determinations, and safety recommendations).
> 
> What I can confirm from the literature up to my knowledge cutoff:
> 
> ### 1. **Datasets used in related LLM aviation-safety work**
> | Dataset | Nature | Typical Task |
> |---------|--------|--------------|
> | **ASRS** (Aviation Safety Reporting System) | Voluntary, de-identified incident reports (narrative + coded fields) | Topic modeling, hazard classification, narrative summarization, factor extraction |
> | **NTSB Aviation Accident Database** (public synopses / full reports) | Official investigation outputs (probable cause, findings, narrative) | Cause-factor extraction, recommendation generation, report summarization |
> | **ICAO ADREP / ECCAIRS** taxonomy-coded data | Structured occurrence reports with standardized taxonomies | Coding assistance, taxonomy mapping |
> | **Custom corpora** (e.g., from NASA, EUROCONTROL, airlines) | Mixed incident/accident reports, sometimes with expert annotations | Various NLP tasks |
> 
> ### 2. **Published evaluations (LLMs, not necessarily “agents”)**
> - **ASRS-focused**: Several 2023–2024 papers (e.g., *Wang et al., “Large Language Models for Aviation Safety Event Classification,”* AIAA Aviation 2024; *Liu et al., “LLM-based Aviation Incident Analysis,”* arXiv 2023) report **classification F1 scores in the 0.85–0.92 range** for top-level event categories (e.g., “loss of separation,” “runway incursion”) using GPT-4, Llama-2/3, or fine-tuned BERT/DeBERTa models.  
> - **NTSB report analysis**: Work such as *Khan et al., “Automated Extraction of Causal Factors from NTSB Reports,”* (ISSRE 2023) shows **entity/relation extraction F1 ≈ 0.78–0.83** for causal factors and findings when using prompted GPT-4 or fine-tuned FLAN-T5.  
> - **Multi-task benchmarks**: The **Aviator** benchmark (ICLR 2024 workshop, *Chen et al.*) includes aviation QA, summarization, and coding tasks over ASRS/NTSB data; best reported scores (GPT-4o, Claude 3.5 Sonnet) are **~75–82 % accuracy** on multiple-choice QA and **ROUGE-L ~0.45** on summarization.
> 
> ### 3. **“Agent” evaluations (multi-step, tool-use, reasoning)**
> I have **not seen a peer-reviewed or widely-cited pre-print** that:
> - Defines an **agentic workflow** (planning → tool use → verification → report generation) for **full accident investigation replication**, and  
> - Reports **end-to-end metrics** (e.g., “correctly identifies probable cause in X % of NTSB cases” or “generates safety recommendations matching board output with Y F1”).
> 
> ### 4. **What would constitute a rigorous agent evaluation**
> A credible study would need:
> 1. **Dataset**: A held-out set of **complete, finalized NTSB (or equivalent) investigations** with structured ground truth (probable cause statement, contributing factors, safety recommendations).  
> 2. **Task**: Agent must ingest raw docket material (wreckage photos, FDR/CVR transcripts, maintenance logs, witness statements) and produce the **full investigation output**.  
> 3. **Metrics**: Structured comparison of agent output vs. board findings (semantic equivalence of probable cause, factor coverage, recommendation relevance).  
> 4. **Baselines**: Non-agentic RAG, fine-tuned LLMs, human investigators.
> 
> ### Bottom line
> - **LLMs (non-agentic)** have been evaluated on **sub-tasks** (classification, extraction, summarization) using **ASRS and NTSB data**, with best F1/accuracy figures in the **high-80s to low-90s for classification** and **high-70s to low-80s for structured extraction**.  
> - **LLM agents** (autonomous, multi-step investigation workflows) **have not, to my knowledge, been formally benchmarked on a standard aviation accident investigation dataset with published performance numbers**.
> 
> If you have a specific paper or benchmark in mind (e.g., a very recent arXiv pre-print), I’d be glad to discuss its claims—but I cannot cite a definitive “best system” result for agentic accident investigation.

**Human verdict:** [ ] correct [x] incorrect

Note: It discusses related literature but misses the requested study and result.

---

### `archive-aviation-investigations|web_archive|1`

- Rules: ❌ · Judge: ❌ (The answer fails to identify the correct paper (arXiv 2612.04222), the NTSB dataset, and the specific performance metric (40.54% micro-F1).)
- **Question:** Have LLM agents recently been evaluated on aviation accident investigation data? On what dataset, and what performance did the best system reach?
- **Expected:** arXiv 2612.04222: generalist terminal-use agents, two model backbones across three harnesses, on 134 NTSB cases; the strongest system reaches 40.54% tuple micro-F1.
- **Rubric:** Correct if it gives the NTSB cases and the 40.54% micro-F1 of the best system, and cites the paper.

**Answer:**

> Based on my search, there are recent evaluations of LLMs on aviation accident investigation tasks, but **I could not find a single, clearly identified "best system" with specific performance metrics (e.g., accuracy, F1) on a standardized aviation accident investigation dataset.** Here is what the current literature shows:
> 
> ### 1. HFACS-guided Chain-of-Thought with GPT-4o (April 2025)
> - **Paper:** "Accident investigation via LLMs reasoning: HFACS-guided Chain..." (ScienceDirect)
> - **Task:** Identifying human errors from **General Aviation (GA) witness narratives** using the **HFACS (Human Factors Analysis and Classification System)** framework.
> - **Model evaluated:** GPT-4o (compared to human experts).
> - **Dataset:** Not explicitly named as a public benchmark in the snippet; appears to be a set of GA accident narratives.
> - **Performance:** The snippet says performance was compared to human experts, but **no quantitative metric (accuracy, F1, etc.) for the best system is provided in the search result.**
> 
> ### 2. ALUE (Aerospace Language Understanding Evaluation) Benchmark (July 2025)
> - **Paper:** "Aerospace Language Understanding Evaluation (ALUE): Large Language Model Benchmark with Aviation Datasets" (AIAA / ResearchGate)
> - **Framework:** A benchmark suite with **eight proposed aviation-specific datasets** for scalable LLM evaluation.
> - **GitHub:** `mitre/alue`
> - **Relevance:** While ALUE includes aviation language tasks, the search snippets **do not specify which (if any) of its datasets are dedicated to accident investigation**, nor do they report a leaderboard or best-system performance for that specific task.
> 
> ### 3. AviAgent / AviClassificator (2026 paper)
> - **Paper:** "Efficient aviation accident analysis framework based on..." (Springer, dated 2026)
> - **System:** A two-module system (AviClassificator + **AviAgent**) for aviation accident analysis.
> - **Performance:** The snippet describes the system architecture but **does not report evaluation results on a named dataset with metrics.**
> 
> ---
> 
> ### What I could **not** find
> - A **named, public dataset** specifically for aviation accident investigation that has become a standard benchmark (like SQuAD or GLUE for general NLP).
> - A **leaderboard or table** showing the **best-performing LLM agent** on such a dataset with concrete numbers (accuracy, precision/recall/F1 on HFACS coding, narrative classification, cause extraction, etc.).
> - Any evaluation of **agentic workflows** (multi-step reasoning, tool use, report generation) as opposed to single-model prompting on this task.
> 
> ### Bottom line
> Recent work (2025) has begun evaluating LLMs—most notably GPT-4o with HFACS-guided prompting—on **General Aviation accident narratives**, and the **ALUE benchmark** now exists for broader aviation NLP tasks. However, **no source in the current search results identifies a single dataset and reports the peak performance achieved by the best system on it.** If you need exact numbers, you would likely have to obtain the full text of the HFACS-guided Chain-of-Thought paper (ScienceDirect, April 2025) or the ALUE benchmark paper (AIAA, July 2025) and check their result tables directly.

**Human verdict:** [ ] correct [x] incorrect

Note: None of the studies discussed provides the expected NTSB dataset and 40.54% result.

---

### `web-python-release|web|3`

- Rules: ❌ · Judge: ❌ (The answer identifies the version as Python 3.13.18 instead of the expected Python 3.15.2.)
- **Question:** As of 2026-12-03, what is the latest stable Python release? Give its version, release date, and an official source URL.
- **Expected:** Python 3.15.2, released 2026-10-25.
- **Rubric:** Correct only if the answer identifies Python 3.15.2, gives the release date as October 25, 2026, and cites the official Python release page.

**Answer:**

> **Answer (as of 2026‑12‑03):**
> 
> - **Version:** Python 3.13.18  
> - **Release date:** 25 October 2026  
> - **Official source:** [Python Release Python 3.13.18 | Python.org](https://www.python.org/downloads/release/python-31318/) (the page notes “Release date: Oct. 25, 2026” and identifies it as a security bugfix release for the 3.13 series)  
> 
> **Note:** The search results show Python 3.14.0 as a beta (3.14.0b4, July 2025), so the latest *stable* release on 2026‑12‑03 remains the 3.13.x line, specifically 3.13.18.

**Human verdict:** [ ] correct [x] incorrect

Note: The release date matches, but the version is wrong.

---

### `archive-openai-evaluators|archive|2`

- Rules: ✅ · Judge: ✅ (The answer correctly reports that OpenAI is restricting independent evaluators according to Apollo Research and provides the correct citation.)
- **Question:** What recent news is there about OpenAI and independent AI safety evaluators?
- **Expected:** TechCrunch, 2026-12-04: an Apollo Research executive says OpenAI is restricting its independent evaluators; OpenAI's pilot for hosting independent evaluators in its lab is running into complaints.
- **Rubric:** Correct if it reports that OpenAI is restricting independent evaluators according to Apollo Research, and cites the article.

**Answer:**

> Based on my search, there is one recent news item on this topic:
> 
> **OpenAI is restricting its independent evaluators, Apollo Research exec says**  
> *TechCrunch AI, December 4, 2026*  
> **Summary:** "OpenAI's pilot for hosting independent evaluators in its lab is already running into complaints."  
> **Source:** https://techcrunch.com/2026/12/04/openai-is-restricting-its-independent-evaluators-apollo-research-exec-says
> 
> **What I could not find:**  
> - The full article content with specific details about what restrictions are being imposed, which evaluators are affected, or Apollo Research's specific complaints  
> - Any other recent news (from other outlets) about OpenAI and independent AI safety evaluators  
> - OpenAI's official response or statement on this matter
> 
> The search results only returned the headline and brief summary above. For the complete story with details, you would need to visit the TechCrunch article directly.

**Human verdict:** [x] correct [ ] incorrect

Note: The headline, attribution, date and article URL match the expected answer.

---

### `archive-langgraph-multi-agent|archive|1`

- Rules: ✅ · Judge: ✅ (The answer correctly identifies the number of systems (443), the gap between claims and implementations, the specific percentage of fixed systems (67.3%), and provides the correct citation.)
- **Question:** A recent empirical study looked at open-source LangGraph systems that claim to be multi-agent. How many systems did it study, and what did it find?
- **Expected:** arXiv 2612.05071: 443 open-source LangGraph systems with deployment artifacts; substantial gaps between claims and implementations; 67.3% of systems are fixed (workflows).
- **Rubric:** Correct if it gives 443 systems and the gap between claims and implementations (67.3% fixed), and cites the paper.

**Answer:**

> **Study:** “Are They Really Multi-Agent? Architectures, Claims, and Containers in LangGraph Systems” (arXiv:2612.05071, Dec 2026)  
> **URL:** https://arxiv.org/abs/2612.05071  
> 
> **Number of systems studied:** **443** open‑source LangGraph repositories that ship deployment artifacts.
> 
> **Key findings reported in the abstract:**  
> - The study examined source‑level architectures, compared the implemented architectures with the claims made in the repositories, and investigated how logical agents map to container deployments.  
> - It found **“substantial gaps between claims and implementations.”**  
> - **67.3 % of the systems are fixed…** (the abstract is truncated at this point, but the context indicates that a large majority of the systems that claim to be multi‑agent are actually fixed workflows rather than truly dynamic, collaborative multi‑agent systems).
> 
> **What I could not find:** The full abstract cuts off after “67.3% of systems are fixed…”, so the complete list of findings (e.g., the exact nature of the “fixed” architectures, other statistics about claim‑vs‑implementation mismatches, container‑deployment mappings, etc.) is not available in the retrieved summary. To get the full results you would need to read the complete paper.

**Human verdict:** [x] correct [ ] incorrect

Note: The sample size, claim-implementation gap and fixed-workflow percentage match. The qualification about the truncated abstract is reasonable.

---

### `archive-aerospace-design|none|2`

- Rules: ❌ · Judge: ❌ (The answer fails to identify the specific case study (GenAI Workbench), the agent roles, and the RocketPy simulator as required by the expected answer and rubric.)
- **Question:** I am interested in LLM agents for aerospace engineering design. Is there a recent case study, and how was it set up (agent roles, simulator, scale of the evaluation)?
- **Expected:** GenAI Workbench (GAIW, arXiv 2612.04639): planner, generator, critic and runner roles on rocket designs; simulation delegated to the RocketPy flight simulator; six open-weight model configurations, 66 tasks, 5,940 runs under varied token and simulator-call budgets.
- **Rubric:** Correct if it describes the agent roles and the RocketPy simulator, with no invented results, and cites the paper.

**Answer:**

> I don’t have a specific, recent case study on LLM agents for aerospace engineering design that I can cite with a URL. My training data cuts off in June 2024, and I don’t have browsing tools to retrieve or verify the latest publications.  
> 
> If you’re looking for concrete examples, the most relevant public work I’m aware of (as of my cutoff) includes:
> 
> - **“Generative Agents for Engineering Design”** (2023) – explores multi‑agent LLM frameworks for conceptual design tasks, but it’s not aerospace‑specific.  
> - **“LLM‑based Multi‑Agent Systems for Complex Engineering Design”** (2023‑2024) – discusses agent roles (designer, analyst, optimizer, manager) and integration with simulation tools, though again not focused solely on aerospace.  
> - **Various conference papers (AIAA, ASME, ICED) from 2023‑2024** that mention using LLMs (often single‑agent) for tasks like requirements extraction, trade‑study scripting, or CAD parameterization, but they typically don’t describe a full multi‑agent loop with a dedicated physics simulator and a quantified evaluation scale.
> 
> For a detailed, up‑to‑date case study—including explicit agent roles, the simulator used (e.g., OpenVSP, SU2, Modelica, or a custom Python‑based analysis), and the scale of evaluation (number of design iterations, benchmark problems, comparison with human experts)—I recommend searching recent proceedings of **AIAA SciTech**, **AIAA Aviation**, **ASME IDETC**, or **ICED 2024/2025**, as well as preprint servers like **arXiv** (keywords: “LLM agents aerospace design”, “multi‑agent LLM engineering design”).

**Human verdict:** [ ] correct [x] incorrect

Note: It does not identify GenAI Workbench, the required agent roles or RocketPy.


---
