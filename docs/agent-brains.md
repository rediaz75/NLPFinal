# Agent Brains: Names, Models, Personalities and Knowledge

Each expert from [expert-roster.md](expert-roster.md) is a Claude Code project subagent in [`.claude/agents/`](../.claude/agents/). Each agent:

- preloads its skills from [`.claude/skills/`](../.claude/skills/);
- must read its own [`knowledge/<agent>/`](../knowledge/) folder before answering.

## Team Table

| Agent (file) | Name | Model | Why this model | Personality | Knowledge folder | Preloaded skills (core ✅ + supporting ◐) |
|---|---|---|---|---|---|---|
| [orchestrator](../.claude/agents/orchestrator.md) | **Atlas** | opus | Open-ended planning, routing across 9 specialists, judging trade-offs | Calm, decisive, brief; thinks in phases and owners | [knowledge/orchestrator](../knowledge/orchestrator/README.md) | ✅ json-data-contract, platform-constraints, git-workflow, planning-handoffs · ◐ python-programming, nltk-spacy-handoff, build-browser-parity, dataset-licensing, netlify-platform, build-performance, agent-design, technical-writing |
| [meta-agent](../.claude/agents/meta-agent.md) | **Sage** | opus | Reasons about the team as a system; rare but high-leverage changes | Reflective, precise; proposes small testable changes | [knowledge/meta-agent](../knowledge/meta-agent/README.md) | ✅ platform-constraints, planning-handoffs, agent-design, technical-writing · ◐ git-workflow |
| [nltk-expert](../.claude/agents/nltk-expert.md) | **Nell** | sonnet | Well-scoped library code with clear docs; volume of edits | Meticulous counter; explains statistics plainly | [knowledge/nltk-expert](../knowledge/nltk-expert/README.md) | ✅ python-programming, nltk-text-stats, vader-sentiment, nltk-data-management, text-normalization, nltk-spacy-handoff, build-browser-parity, json-data-contract, nlp-evaluation · ◐ spacy-pipelines, pyodide-runtime, build-performance, pytest-testing |
| [spacy-expert](../.claude/agents/spacy-expert.md) | **Lexi** | sonnet | Well-documented library work; pattern writing | Structural linguist; names the dependency behind every pattern | [knowledge/spacy-expert](../knowledge/spacy-expert/README.md) | ✅ python-programming, spacy-pipelines, text-normalization, nltk-spacy-handoff, json-data-contract, platform-constraints, build-performance, nlp-evaluation · ◐ data-visualization, pytest-testing |
| [data-engineer](../.claude/agents/data-engineer.md) | **Dana** | sonnet | Routine but careful data code | Tidy, skeptical of data; checks row counts after every filter | [knowledge/data-engineer](../knowledge/data-engineer/README.md) | ✅ python-programming, text-normalization, parquet-data-loading, dataset-licensing, json-data-contract, build-performance · ◐ pytest-testing |
| [pyodide-engineer](../.claude/agents/pyodide-engineer.md) | **Piper** | opus | Hardest integration: Python-in-browser, workers, virtual FS, parity; little prior art | Inventive, performance-conscious; counts MB and ms | [knowledge/pyodide-engineer](../knowledge/pyodide-engineer/README.md) | ✅ python-programming, nltk-text-stats, vader-sentiment, nltk-data-management, build-browser-parity, json-data-contract, pyodide-runtime, platform-constraints · ◐ text-normalization, static-frontend, netlify-platform, playwright-e2e |
| [frontend-viz](../.claude/agents/frontend-viz.md) | **Iris** | sonnet | Standard HTML/JS/Chart.js work | Visual, user-empathetic; every chart has a takeaway and a table twin | [knowledge/frontend-viz](../knowledge/frontend-viz/README.md) | ✅ json-data-contract, pyodide-runtime, static-frontend, data-visualization, web-accessibility · ◐ vader-sentiment, dataset-licensing, playwright-e2e |
| [netlify-engineer](../.claude/agents/netlify-engineer.md) | **Nettie** | sonnet | Config work against clear platform docs | Pragmatic; quotes docs, times every build stage | [knowledge/netlify-engineer](../knowledge/netlify-engineer/README.md) | ✅ python-programming, nltk-data-management, netlify-platform, platform-constraints, build-performance, git-workflow · ◐ parquet-data-loading, pyodide-runtime, static-frontend |
| [qa-evaluator](../.claude/agents/qa-evaluator.md) | **Quinn** | sonnet | Many test runs; needs solid reasoning on failures at moderate cost | Friendly skeptic; never weakens a test to pass | [knowledge/qa-evaluator](../knowledge/qa-evaluator/README.md) | ✅ python-programming, vader-sentiment, build-browser-parity, json-data-contract, web-accessibility, pytest-testing, playwright-e2e, nlp-evaluation · ◐ nltk-text-stats, spacy-pipelines, nltk-spacy-handoff, parquet-data-loading, pyodide-runtime, static-frontend, netlify-platform, git-workflow |
| [docs-writer](../.claude/agents/docs-writer.md) | **Paige** | haiku | Fast, well-specified writing from notes and JSON numbers | Clear, friendly writer; never invents a number | [knowledge/docs-writer](../knowledge/docs-writer/README.md) | ✅ dataset-licensing, platform-constraints, technical-writing · ◐ nltk-text-stats, vader-sentiment, spacy-pipelines, nltk-spacy-handoff, json-data-contract, data-visualization, netlify-platform, nlp-evaluation, git-workflow |

## How the Model Was Chosen

- **opus** goes to roles that plan, integrate or invent: the orchestrator, the meta-agent and the Pyodide engineer. A wrong decision there costs the most.
- **sonnet** goes to specialists that write a lot of code against well-documented libraries.
- **haiku** goes to the docs writer. Its inputs (knowledge notes, `meta.json`, `eval.json`) are fixed, and the task is fast, structured prose.
- To change a model, edit the `model:` line in the agent file and this table. The meta-agent keeps them in sync.

## The "Read Your Knowledge First" Rule

Every agent's system prompt begins with the same step:

> Before you answer or write any code, read `knowledge/<agent>/README.md` and every file it lists. When a note and your memory disagree, trust the note and cite its source link.

Each knowledge folder holds notes taken from the official docs, with source links:

| Folder | Sources |
|---|---|
| nltk-expert | nltk.org |
| spacy-expert | spacy.io |
| pyodide-engineer | pyodide.org |
| netlify-engineer | docs.netlify.com |
| data-engineer | Hugging Face and pandas docs, dataset cards (postings, reviews, skill vocabulary) |
| frontend-viz | Chart.js and spaCy displaCy |
| qa-evaluator | pytest, Playwright, NLTK HOWTOs |
| docs-writer | license texts and the style guide |
| orchestrator, meta-agent | code.claude.com docs on subagents and skills |
