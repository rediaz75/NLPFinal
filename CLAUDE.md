# Job Posting Skills Finder: Team Guide

This is an NLP final project. It analyzes **employee reviews** (Glassdoor) with **both NLTK and spaCy** to show:

- the most common words and collocations;
- the companies, locations and job titles mentioned;
- sentiment.

It is deployed **only on Netlify**.

## Locked Decisions

1. **Netlify only.** The app is a static site plus a Python build step. There are no outside servers, APIs or databases, and no Python Netlify Functions (Functions are TS/JS).
2. **Build time.** `pipeline/build_data.py` runs NLTK and spaCy over a seeded sample of the review dataset and writes static JSON to `site/data/`.
3. **Browser.** NLTK 3.9.4 runs in Pyodide 314.0.8 (jsDelivr CDN, Web Worker) for "Analyze your own review". **spaCy never runs in the browser**, because Pyodide does not include it.
4. **Dataset.** Hugging Face `sohaibmalik/glassdoor_reviews` (Parquet, no login), mirroring Kaggle `davidgauthier/glassdoor-job-reviews`. It is the primary corpus.
5. **Parity.** The build and the browser share one `pipeline/nlp_core.py`, which is copied to `site/py/`. It uses only the standard library and nltk.

> Note: `docs/01-nltk.md`–`docs/03-dataset.md` were written before decision 4. They still describe job postings as the primary corpus. Where they conflict, this file and `knowledge/` win.

## The Team

Start the team lead with:

```bash
claude --agent orchestrator
```

The orchestrator (Atlas) delegates to the specialists below. You can also call a specialist directly, for example: "Ask the nltk-expert to …".

| Agent | Name | Model | Owns |
|---|---|---|---|
| orchestrator | Atlas | opus | Plan, delegate, integrate, enforce decisions |
| meta-agent | Sage | opus | Agent/skill/knowledge definitions, team health |
| nltk-expert | Nell | sonnet | `nlp_core.py`, tokens, stopwords, FreqDist, collocations, VADER |
| spacy-expert | Lexi | sonnet | `spacy_stage.py`: entities, noun chunks, lemmas, aspects, displaCy JSON |
| data-engineer | Dana | sonnet | Parquet loading, sampling, cleaning, schemas, `meta.json` |
| pyodide-engineer | Piper | opus | Web Worker, Pyodide, `nltk_data.zip`, parity |
| frontend-viz | Iris | sonnet | `site/` HTML/JS, Chart.js, accessibility |
| netlify-engineer | Nettie | sonnet | `netlify.toml`, `requirements.txt`, build time |
| qa-evaluator | Quinn | sonnet | `tests/`, Playwright, `eval.json` |
| docs-writer | Paige | haiku | README, report, attribution |

Details on models, personalities and skills are in [docs/agent-brains.md](docs/agent-brains.md). Roles and the skills matrix are in [docs/expert-roster.md](docs/expert-roster.md).

## Rules for Every Agent

- **Read your knowledge first.** Before answering, read `knowledge/<your-agent-name>/README.md` and every file it lists. Trust the notes over memory and cite their source links.
- Stay in your lane. Report back with a summary of 10 lines or fewer, the changed paths, the commands you ran and any open questions.
- Never contradict a locked decision. Raise it with the orchestrator, who asks the user.
- Changes to the JSON contract (`knowledge/data-engineer/json-contract.md`) need the orchestrator's approval.
- Never weaken a test to make it pass. Never commit secrets, the full dataset or `nltk_data/`.

## Layout

```
.claude/agents/       10 subagents (one .md each)
.claude/skills/       25 skills (<name>/SKILL.md), preloaded by agents via `skills:`
knowledge/<agent>/    reference notes from official docs, with source links
docs/                 research (01–04), expert-roster.md, agent-brains.md
pipeline/             (to build) build_data.py, nlp_core.py, nltk_stage.py, spacy_stage.py, schemas/, patterns/
site/                 (to build) index.html, app.js, worker.mjs, data/*.json, py/
tests/                (to build) pytest + Playwright
netlify.toml, requirements.txt   (to build)
```

## Commands (once the code exists)

```bash
pip install -r requirements.txt
python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon
NLTK_DATA=$PWD/nltk_data python pipeline/build_data.py --sample 2000 --out site/data
python -m http.server -d site 8000
pytest -q -m "not slow"
```
