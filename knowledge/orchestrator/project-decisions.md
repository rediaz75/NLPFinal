# Locked Decisions and Phase Plan

Sources: user decisions recorded in [../../docs/expert-roster.md](../../docs/expert-roster.md). Platform facts are in [../netlify-engineer/](../netlify-engineer/README.md) and [../pyodide-engineer/](../pyodide-engineer/README.md).

## Locked (change only if the user says so)
1. **Everything runs on Netlify.** No outside servers, APIs or databases.
2. **Build-time NLP.** NLTK + spaCy run in `pipeline/build_data.py` during the Netlify build and write static JSON to `site/data/`.
3. **Browser NLP.** NLTK (3.9.4) runs in Pyodide inside a Web Worker for **"Find Skills for Job Posting"**. The user **pastes the job description text** (no URL fetching). spaCy never runs in the browser.
4. **Datasets.**
   - Primary: **LinkedIn job postings** (HF `datastax/linkedin_job_listings`, mirror of Kaggle `arshkon/linkedin-job-postings`, CC BY-SA 4.0) for words, phrases, skills, entities, companies, locations and titles.
   - Secondary: **Glassdoor reviews** (HF `sohaibmalik/glassdoor_reviews`) for VADER sentiment per company only.
   - Both are Parquet, no login, seeded samples.
5. **No Python in Netlify Functions.** Functions are TS/JS. Go-via-Lambda is deprecated (rejected from July 1, 2027).
6. **One shared module.** `nlp_core.py` is imported by the build and copied to `site/py/` for Pyodide (parity).

## Phases (from the roster)
| Phase | Lead | Output |
|-------|------|--------|
| 0 Plan | orchestrator, meta-agent | Task board, agent definitions |
| 1 Data | data-engineer | `pipeline/load.py`, sample, `meta.json`, schemas |
| 2 NLTK | nltk-expert | `nlp_core.py`, `nltk_stage.py` |
| 3 spaCy | spacy-expert | `spacy_stage.py`, patterns |
| 4 Browser | pyodide-engineer | `site/worker.mjs`, `site/py/`, `nltk_data.zip` |
| 5 UI | frontend-viz | `site/index.html`, `app.js`, charts |
| 6 Deploy | netlify-engineer | `netlify.toml`, `requirements.txt`, build timing |
| 7 Test | qa-evaluator | `tests/`, `eval.json` |
| 8 Docs | docs-writer | README, report |

Phases 2 and 3 can run in parallel after phase 1. Phase 4 needs `nlp_core.py` from phase 2.
