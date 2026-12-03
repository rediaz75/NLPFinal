# Job Posting Skills Finder: Team Guide

This is an NLP final project. It analyzes **job postings** (LinkedIn) with **both NLTK and spaCy** to show:

- the most requested skills;
- the most common words and collocations;
- the companies, locations and job titles.

It adds **employer sentiment** from Glassdoor reviews (VADER), and a live **"Find Skills for Job Posting"** box where a visitor pastes a job description.

It is deployed **only on Netlify**.

## Locked Decisions

1. **Netlify only.** The app is a static site plus a Python build step. There are no outside servers, APIs or databases, and no Python Netlify Functions (Functions are TS/JS).
2. **Build time.** `pipeline/build_data.py` runs NLTK and spaCy over a seeded sample of the job postings, runs VADER over a seeded sample of the reviews, and writes static JSON to `site/data/`.
3. **Browser.** NLTK 3.9.4 runs in Pyodide 314.0.8 (jsDelivr CDN, Web Worker) for **"Find Skills for Job Posting"**.
   - The user **pastes the job description text** into a field. The app never fetches URLs: browsers block cross-site fetches (CORS), and job sites block scraping.
   - NLTK matches skills against `skill_vocab.json` (`MWETokenizer`) and shows the top words and phrases. There is no VADER in the browser.
   - **spaCy never runs in the browser**, because Pyodide does not include it.
4. **Datasets.**
   - **Primary: LinkedIn job postings**, from Hugging Face `datastax/linkedin_job_listings`, which mirrors Kaggle `arshkon/linkedin-job-postings` (**CC BY-SA 4.0**, ShareAlike). It feeds the skills, words, phrases, entities, companies, locations and titles.
   - **Secondary: Glassdoor reviews**, from Hugging Face `sohaibmalik/glassdoor_reviews`. It is used **only** for VADER sentiment per company, joined to postings on a normalized company name.
   - Both are Parquet and need no login.
5. **Parity.** The build and the browser share one `pipeline/nlp_core.py`, which is copied to `site/py/`. It uses only the standard library and nltk.

> Where any doc conflicts with this file, this file and `knowledge/` win.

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
| nltk-expert | Nell | sonnet | `nlp_core.py`, tokens, stopwords, FreqDist, collocations, browser skill matching, VADER on reviews |
| spacy-expert | Lexi | sonnet | `spacy_stage.py`: entities, SKILL EntityRuler, noun chunks, lemmas, "experience with X", displaCy JSON |
| data-engineer | Dana | sonnet | Postings and reviews loading, sampling, cleaning, skill vocabulary, schemas, `meta.json` |
| pyodide-engineer | Piper | opus | "Find Skills for Job Posting": Web Worker, Pyodide, `nltk_data.zip`, parity |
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
- Never weaken a test to make it pass. Never commit secrets, the full datasets or `nltk_data/`.
- Never publish `PERSON` entities. Credit CC BY-SA 4.0 for the postings, and share the derived data under the same license.

## Layout

```
.claude/agents/       10 subagents (one .md each)
.claude/skills/       25 skills (<name>/SKILL.md), preloaded by agents via `skills:`
knowledge/<agent>/    reference notes from official docs, with source links
docs/                 research (01–04), expert-roster.md, agent-brains.md
pipeline/             load.py, build_data.py, nlp_core.py, nltk_stage.py, spacy_stage.py, evaluate.py, make_skill_vocab.py, schemas/, patterns/
site/                 index.html, resources.html, app.js, styles.css, worker.mjs, workerApi.mjs, data/*.json (snapshot), py/
tests/                pytest unit/schema/small-build/parity + Playwright e2e (tests/e2e), fixtures/
data/                 small offline fallback samples
netlify.toml, requirements.txt, requirements-dev.txt
docs/task-board.md    decisions made during the build
docs/report.md        final project report
```

## Commands

```bash
pip install -r requirements.txt
python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon
NLTK_DATA=$PWD/nltk_data python pipeline/build_data.py --sample 2000 --out site/data   # small local sample
python -m http.server -d site 8000
NLTK_DATA=$PWD/nltk_data pytest -q -m "not slow"                                   # fast suite
NLTK_DATA=$PWD/nltk_data NODE_USE_ENV_PROXY=1 pytest -q -m slow --tracing off      # Playwright e2e + Pyodide parity
```

The full build (same as production) is `python pipeline/build_data.py --out site/data`. Deploy previews use `--sample 2000 --spacy-sample 400 --reviews 5000`.
