# Task Board

Owner of this file: orchestrator (Atlas). Updated after every hand-back.
Source of the plan: [build-prompt.md](build-prompt.md) and [../knowledge/orchestrator/project-decisions.md](../knowledge/orchestrator/project-decisions.md).

## Phases

| # | Task | Owner (lane) | Output | Acceptance check | Status |
|---|------|--------------|--------|------------------|--------|
| 0 | Plan, task board, `.gitignore`, venv | orchestrator | this file | file exists | done |
| 1 | Download + sample postings and reviews, fallback samples, skill vocab, schemas, `build_data.py`, companies/locations/titles | data-engineer | `pipeline/load.py`, `pipeline/build_data.py`, `pipeline/make_skill_vocab.py`, `pipeline/schemas/*.json`, `pipeline/patterns/`, `data/sample_*.parquet` | build writes JSON that validates | done |
| 1 | `netlify.toml`, `requirements.txt` | netlify-engineer | both files | `pip install -r requirements.txt` in a clean 3.12 venv + exact build command | done |
| 2 | Tokenizer, stopwords, FreqDist, collocations, VADER, `analyze()` | nltk-expert | `pipeline/nlp_core.py`, `pipeline/nltk_stage.py`, `pipeline/domain_stopwords.txt` | `pytest tests/test_nlp_core.py tests/test_nltk_stage.py` | done |
| 3 | SKILL ruler, skills in context, entities, noun chunks, samples | spacy-expert | `pipeline/spacy_stage.py` | `pytest tests/test_spacy_stage.py` | done |
| 4 | Worker, `nltk_data.zip`, copy of `nlp_core.py` | pyodide-engineer | `site/worker.mjs`, `site/workerApi.mjs`, `site/py/*` | parity test under Node Pyodide | done |
| 5 | Static site, 9 views, Resources page | frontend-viz | `site/index.html`, `site/app.js`, `site/styles.css`, `site/resources.html` | Playwright e2e | done |
| 7 | pytest, schema tests, small build, parity, Playwright, `eval.json` | qa-evaluator | `tests/`, `pipeline/evaluate.py`, `site/data/eval.json` | `pytest -q` | done (87 passed) |
| 8 | README, in-app help, attribution | docs-writer | `README.md`, help text in `site/index.html`, footer, Resources page | numbers match `eval.json`/`meta.json` | done |
| R | Peer reviews (read-only specialist runs) | nltk-expert, spacy-expert, pyodide-engineer, netlify-engineer, meta-agent | findings fixed or listed below | all five said "no blocking issues" | done |

## Decisions made by the orchestrator during the run (no user available)

1. **Delegation mode.** This session had no Agent tool. Specialists started headlessly (`claude -p --agent <name>`) could read files but could not write files or run commands without permission prompts that nobody could answer, and the orchestrator did not bypass the permission system. So the orchestrator wrote each specialist's part itself, following that specialist's `knowledge/<agent>/` notes and skills. The specialists did the gold labeling (qa-evaluator) and the five peer reviews in read-only runs.
2. **Local Python.** A clean Python 3.12 venv to match Netlify `PYTHON_VERSION = "3.12"`; `pip install -r requirements.txt` as Netlify does.
3. **Sample sizes.** Production: 10,000 postings for NLTK, the first 2,000 of them for spaCy (truncated to 5,000 characters), 20,000 reviews. Deploy previews and branch deploys: 2,000 / 400 / 5,000.
4. **Reviews sampling.** Matched-company reviews first, capped at 200 per company so one big firm (IBM has 60k reviews) cannot fill the sample; then a random top-up to 20,000.
5. **Company join key.** Lowercase, punctuation removed, legal suffixes dropped, all spaces removed (so "McDonald-s" = "McDonald's", "J-P-Morgan" = "J.P. Morgan").
6. **Skill vocabulary.** data_jobs skills with ≥ 20 occurrences, minus ambiguous English words and person names (`excluded_seed_skills.txt`); "R" and "C" kept case-sensitive, "go" dropped; general skills added; 17 skills from the LLR bigram list **agent-reviewed, needs human spot-check** (`skills_from_collocations.txt`). 378 skills.
7. **Gold labels.** `tests/fixtures/skills_gold.jsonl` (30) and `ner_gold.jsonl` (50) were labeled by the qa-evaluator agent, blind to extractor output. They are agent-labeled and need a human spot-check; `eval.json` and the README say so. One NER label that was not verbatim in its text ("Inspire Medical Systems") was corrected to the literal text ("Inspire") without looking at model output.
8. **Collocation precision@20** is agent-judged (`tests/fixtures/collocation_judgments.json`, criterion inside the file).
9. **Trigram ranking.** NLTK trigram LLR is dominated by any strong inner pair, so trigrams are ranked by frequency (LLR and PMI still reported). Bigrams stay ranked by LLR.
10. **N-gram boundaries.** N-grams never cross postings, bullets or sentences (`nlp_core.segments`), in the build and the browser.
11. **SKILL patterns** are token patterns (`LOWER` per token, `ORTH` for R/C) instead of phrase patterns: the EntityRuler ran every phrase pattern through the whole pipeline (spaCy warning W012). No company ORG patterns were added, so the ORG-vs-`company_name` agreement measures the statistical model, not a lookup.
12. **JSON contract v2** (approved): every file is an object with `library`; added `skills_nltk.json`; `companies/locations/titles` are `nltk`; see `knowledge/data-engineer/json-contract.md`.
13. **Committed data snapshot.** `site/data/*.json` and `site/py/*` are committed from the local production build so the README numbers and e2e tests have a fixed reference. Netlify regenerates them on every deploy.
14. **Filters** in the e2e tests are the search boxes on Companies, Locations, Job titles and Skills in context.
15. **Report file.** The tooling in this run refused to create `docs/report.md`, so the README's Evaluation section carried the results. *Follow-up (after the run):* `docs/report.md` has since been written from `eval.json` and `meta.json`.
16. **Production fallback.** A production build (`CONTEXT=production`) fails instead of publishing the 1,000-row fallback sample; `ALLOW_FALLBACK=1` overrides.
17. **Pytest tracing flag.** `--tracing off` (pytest-playwright); `--trace` in pytest opens the debugger.

## Peer reviews (all: "no blocking issues")

| Reviewer → subject | Fixed | Left open (why) |
|--------------------|-------|-----------------|
| nltk-expert → `spacy_stage.py` | JOB_TITLE ruler moved after `ner`; case-insensitive stop checks; vocab skills never stop-filtered; `skills.txt` duplicate-key and case checks | Different samples for the two skill views (documented in UI notes and README) |
| spacy-expert → `nlp_core.py`, `nltk_stage.py` | Block tags and bullets become line breaks; n-grams within lines/sentences; `.Js`/`.Net` not split; docstring | Digit-leading tokens (`401k`, `3D`) are not tokens (no vocabulary skill needs them) |
| pyodide-engineer → worker wiring | init-error vs. runtime error; safe `JSON.parse`; timeouts; status replay; 20,000-char cap in the worker; bare-domain links refused; `finally` cleanup | — |
| netlify-engineer → build + config | production fails instead of silent fallback; retry on `HTTPException`; `Content-Length` check | `NETLIFY_CACHE_DIR` persistence and build memory limit are not confirmed in our notes (check the second deploy log for `cache hit`; peak RSS was about 3.2 GB locally); HF `refs/convert/parquet` is not pinned to a revision |
| meta-agent → team health | JSON contract rewritten to match the schemas; parity checked in the fast suite via committed expected outputs; conftest reuses `read_vocab()` | Notes `netlify-engineer/netlify-toml.md` and `pyodide-engineer/files-and-nltk-data.md` still show `build/nltk_data` and `--sample 20000`; `docs/expert-roster.md` §92 says `site/nltk_data/` (meta-agent to update) |
