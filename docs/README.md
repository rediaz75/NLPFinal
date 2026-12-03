# Job Posting Skills Finder: Research Docs

This folder holds the research behind our NLP final project. It is written as context for the team of expert agents that will build the app.

**Use case.** A *Job Posting Skills Finder* reads a corpus of job postings and shows:
- the most common **skill words** and **collocations**, such as "machine learning" and "project management";
- the **companies**, **locations** and **job titles** found in the postings;
- (optional) **sentiment** of employee reviews for the companies found, using VADER.

**Hard requirements.** The app must use **both NLTK and spaCy**, and it must be **deployed on Netlify**.

## Documents

| # | File | Topic |
|---|------|-------|
| 1 | [01-nltk.md](01-nltk.md) | What NLTK does best here: tokenizing, stopwords, VADER sentiment, frequency distributions, collocations |
| 2 | [02-spacy.md](02-spacy.md) | What spaCy does best here: named entities, noun chunks, lemmas, dependency parsing, PhraseMatcher |
| 3 | [03-dataset.md](03-dataset.md) | Free, public datasets: job postings (main corpus) and company reviews (for VADER) |
| 4 | [04-netlify-deployment.md](04-netlify-deployment.md) | What Netlify can and cannot run (build-time Python, Functions languages, Pyodide), plus the recommended architecture |
| 5 | [expert-roster.md](expert-roster.md) | The 10 expert agents (orchestrator, meta, NLTK, spaCy, …), their job descriptions and a shared-skills matrix |
| 6 | [agent-brains.md](agent-brains.md) | Each agent's name, model, personality, preloaded skills and knowledge folder |
| 7 | [build-prompt.md](build-prompt.md) | The prompt the orchestrator ran to build the app |
| 8 | [task-board.md](task-board.md) | Phases and every decision the orchestrator made during the build |
| 9 | [report.md](report.md) | **Final project report**: data, methods, results, evaluation, limitations |

The agents themselves are in [`../.claude/agents/`](../.claude/agents/), their skills are in [`../.claude/skills/`](../.claude/skills/), and their reference notes are in [`../knowledge/`](../knowledge/). For how the team works, see [`../CLAUDE.md`](../CLAUDE.md).

> **Final decisions:**
> - Job postings are the primary corpus, and Glassdoor reviews are used only for employer sentiment.
> - Everything runs on Netlify.
> - The live browser feature is **"Find Skills for Job Posting"**: paste a job description's text, and NLTK finds the skills.
>
> Where this folder disagrees with [`../CLAUDE.md`](../CLAUDE.md), `CLAUDE.md` wins.

## Decisions at a glance

1. **Division of labor.**
   - **NLTK** handles statistics over word sequences: tokenizing, stopword filtering, `FreqDist` counts, bigram and trigram collocations (PMI and likelihood ratio), and VADER sentiment.
   - **spaCy** handles linguistic structure: NER for `ORG`/`GPE`/`LOC`, noun chunks as candidate skill phrases, lemmas for normalizing words, dependency parses for patterns such as "experience **with** X", and `PhraseMatcher` against a skills list.
2. **Dataset.**
   - Main corpus: **LinkedIn Job Postings 2023–2024**. It has about 124k postings with `title`, `company_name`, `location` and `description`. The Kaggle original is licensed CC BY-SA 4.0. A copy that needs no login is on Hugging Face as `datastax/linkedin_job_listings`, in Parquet format.
   - Secondary corpus, for employer sentiment only: **Glassdoor reviews**, on Hugging Face as `sohaibmalik/glassdoor_reviews`. It has about 839k rows with `firm`, `pros`, `cons`, `headline` and ratings.
3. **Deployment architecture.**
   - **Netlify Functions do not run Python.** They support TypeScript/JavaScript, plus Go through a Lambda-compatibility mode that is deprecated.
   - **Pyodide has NLTK but not spaCy.**
   - The Netlify **build** does run Python with `pip install -r requirements.txt`.
   - So the recommended design is: **run the full NLTK + spaCy pipeline at build time, write static JSON, and serve a static front end (HTML/JS) from Netlify's CDN.** The in-browser **"Find Skills for Job Posting"** feature runs NLTK in Pyodide on a pasted job description.
   - Details and fallbacks are in [04-netlify-deployment.md](04-netlify-deployment.md).

## Research date

Research was done on 2026-12-03. Version numbers and limits came from official docs on that date and may change, so check them again before you lock dependencies.
