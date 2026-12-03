# Project Facts (Single Source of Truth for Prose)

Sources: [../../docs/expert-roster.md](../../docs/expert-roster.md), [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md), [../../CLAUDE.md](../../CLAUDE.md).

| Fact | Value |
|------|-------|
| App | "Job Posting Skills Finder": skills, common words and collocations, companies, locations and job titles from **job postings**, plus employer sentiment from **Glassdoor reviews** |
| Hosting | **Netlify only**. No outside servers, no Netlify Functions running Python |
| Build | Python on the Netlify build image (Ubuntu 24.04), `PYTHON_VERSION` in `netlify.toml`, `requirements.txt` auto-installed |
| NLTK at build | Tokenize, stopwords, FreqDist, collocations (bigrams/trigrams, LLR + PMI) on postings; VADER on reviews |
| spaCy at build | `en_core_web_sm` 3.8.0: entities (ORG/GPE/LOC), `SKILL` matches (EntityRuler/PhraseMatcher), noun chunks, lemmas, "experience with X" dependency patterns |
| Browser | Pyodide 314.0.8 (jsDelivr CDN) running **NLTK 3.9.4 only** in a Web Worker for **"Find Skills for Job Posting"** (user pastes the description text; no URLs) |
| spaCy in browser | **Not possible**: not in Pyodide's package list |
| Datasets | Primary: LinkedIn job postings (HF `datastax/linkedin_job_listings`, 123.8k rows, CC BY-SA 4.0). Secondary: Glassdoor reviews (HF `sohaibmalik/glassdoor_reviews`, 838.6k rows) for sentiment. Seeded samples (`random_state=42`) |
| Evaluation | VADER compound vs. `overall_rating` (reviews); NER precision and `ORG` vs. `company_name` agreement (postings); skill-extraction precision on hand-labeled postings; PMI vs. LLR Spearman |

The report is `docs/report.md`. Do not write a number into the report unless it appears in `site/data/meta.json` or `site/data/eval.json`. Mark it TBD until then.

Docs `01`–`03` match the locked decisions: postings are primary and reviews are for sentiment.
