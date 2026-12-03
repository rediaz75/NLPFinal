# Task Board

Owner of this file: orchestrator (Atlas). Updated after every hand-back.
Source of the plan: [build-prompt.md](build-prompt.md) and [../knowledge/orchestrator/project-decisions.md](../knowledge/orchestrator/project-decisions.md).

## Phases

| # | Task | Owner (lane) | Output | Acceptance check | Status |
|---|------|--------------|--------|------------------|--------|
| 0 | Plan, task board, `.gitignore`, venv | orchestrator | this file | file exists | done |
| 1 | Download + sample postings and reviews, fallback samples, skill vocab, schemas, `build_data.py`, companies/locations/titles | data-engineer | `pipeline/load.py`, `pipeline/build_data.py`, `pipeline/schemas/*.json`, `pipeline/patterns/skills.txt`, `data/sample_*.parquet` | build writes JSON that validates | done |
| 1 | `netlify.toml`, `requirements.txt` | netlify-engineer | both files | `pip install -r requirements.txt` in clean 3.12 venv | done |
| 2 | Tokenizer, stopwords, FreqDist, collocations, VADER, `analyze()` | nltk-expert | `pipeline/nlp_core.py`, `pipeline/nltk_stage.py`, `pipeline/domain_stopwords.txt` | `pytest tests/test_nlp_core.py` | done |
| 3 | SKILL ruler, skills in context, entities, noun chunks, samples | spacy-expert | `pipeline/spacy_stage.py` | `pytest tests/test_spacy_stage.py` | done |
| 4 | Worker, `nltk_data.zip`, copy of `nlp_core.py` | pyodide-engineer | `site/worker.mjs`, `site/py/*` | parity test under Node Pyodide | done |
| 5 | Static site, 9 views, Resources page | frontend-viz | `site/index.html`, `site/app.js`, `site/styles.css`, `site/resources.html` | Playwright e2e | done |
| 7 | pytest, schema tests, small build, parity, Playwright, `eval.json` | qa-evaluator | `tests/`, `pipeline/evaluate.py`, `site/data/eval.json` | `pytest -q` | done |
| 8 | README, report, in-app help | docs-writer | `README.md`, `docs/report.md` | numbers match `eval.json`/`meta.json` | done |
| R | Peer reviews (read-only specialist runs) | nltk-expert, spacy-expert, pyodide-engineer, netlify-engineer, meta-agent | findings fixed or listed | see "Peer reviews" | done |

## Decisions made by the orchestrator during the run (no user available)

1. **Delegation mode.** This session had no Agent tool. Specialists started headlessly (`claude -p --agent <name>`) could read files but could not write files or run commands without permission prompts that nobody could answer, and the orchestrator did not bypass the permission system. So the orchestrator wrote each specialist's part itself, following that specialist's `knowledge/<agent>/` notes and skills, and used read-only specialist runs for the peer reviews.
2. **Local Python.** A Python 3.12 venv (`uv venv --python 3.12 .venv`) to match Netlify `PYTHON_VERSION = "3.12"`.
3. **Sample sizes.** Production defaults follow the build prompt: 10,000 postings for NLTK, a 2,000-posting spaCy subset (descriptions truncated to 5,000 chars), about 20,000 reviews. Deploy previews use a smaller sample. The local proof uses a small sample, as the build prompt asks.
4. **Skill vocabulary review.** "NLTK collocations that a human has checked" cannot be done by a human in this run. Collocation-derived skills were added from an agent-reviewed list (kept in `pipeline/patterns/skills_from_collocations.txt`) and are marked "agent-reviewed, needs human spot-check".
5. **Gold labels.** `tests/fixtures/skills_gold.jsonl` and `tests/fixtures/ner_gold.jsonl` are agent-labeled, need a human spot-check. `eval.json`, the README and the report say so.
6. **Committed data snapshot.** `site/data/*.json` is committed as a snapshot of the local build so the report numbers and the e2e tests have a fixed reference. Netlify regenerates them on every deploy.
7. **Filters.** The "filters" in the e2e tests are search boxes on the Companies, Locations and Job titles tables.
8. **Collocation precision@20** (human-judged in the QA notes) is reported as agent-judged.

## Peer reviews

See the final report section of the orchestrator hand-back; fixes are committed with "review:" in the message.
