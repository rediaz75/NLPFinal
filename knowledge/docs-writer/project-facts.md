# Project Facts (Single Source of Truth for Prose)

Sources: [../../docs/expert-roster.md](../../docs/expert-roster.md), [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md), [../../CLAUDE.md](../../CLAUDE.md).

| Fact | Value |
|------|-------|
| App | "Job Posting Skills Finder", run over **employee reviews**: common words and collocations, companies, locations, job titles, sentiment |
| Hosting | **Netlify only**. No outside servers, no Netlify Functions running Python |
| Build | Python on the Netlify build image (Ubuntu 24.04), `PYTHON_VERSION` in `netlify.toml`, `requirements.txt` auto-installed |
| NLTK at build | Tokenize, stopwords, FreqDist, collocations (bigrams/trigrams, LLR + PMI), VADER |
| spaCy at build | `en_core_web_sm` 3.8.0: entities (ORG/GPE/LOC), noun chunks, lemmas, dependency-based aspects |
| Browser | Pyodide 314.0.8 (jsDelivr CDN) running **NLTK 3.9.4 only** in a Web Worker for "Analyze your own review" |
| spaCy in browser | **Not possible**: not in Pyodide's package list |
| Dataset | Glassdoor reviews, 838.6k rows; seeded sample (`random_state=42`) |
| Evaluation | VADER compound vs. `overall_rating`; NER precision on 50 hand-labeled reviews; PMI vs. LLR Spearman |

Do not write a number into the report unless it appears in `site/data/meta.json` or `site/data/eval.json`. Mark it TBD until then.

Known stale text: `docs/01`–`03` still describe job postings as the primary corpus. The locked decision (reviews are primary) is in `CLAUDE.md`.
