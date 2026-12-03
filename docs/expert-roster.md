# Expert Roster: Agents to Design, Build, Test and Deploy the Skills Finder

## Locked Decisions (Inputs to Every Agent)

1. **Everything runs on Netlify.** There are no outside servers, APIs or second hosts.
2. **Architecture** (see [04-netlify-deployment.md](04-netlify-deployment.md), Options A + B):
   - **Build time (Netlify build, Python):** NLTK **and** spaCy run over **job postings** (LinkedIn, primary). VADER runs over **Glassdoor reviews** (secondary) for employer sentiment. See [03-dataset.md](03-dataset.md). Results are written as static JSON.
   - **Serve time (Netlify CDN):** a static HTML/JS site loads the JSON and draws the charts.
   - **In the browser (Pyodide):** NLTK runs live for **"Find Skills for Job Posting"**: the user pastes a job description's text (no URLs), and NLTK matches skills and counts words and phrases. spaCy is not available in Pyodide, so spaCy results exist only for the precomputed dataset.
3. Because of this, the roster covers only what a **static site**, a **Python build step** and **Pyodide** need. There are no backend, database or server-ops roles.

## The Roster (10 Agents)

| # | Agent | Code | One-line job description |
|---|-------|------|--------------------------|
| 1 | **Orchestrator Agent** | ORCH | Turns the project goal into a plan, assigns tasks to the other agents, enforces the locked decisions and the JSON data contract, merges the work, and decides when each milestone is done. |
| 2 | **Meta Agent** | META | Designs and improves the agent team itself: writes and tunes each agent's prompt, tools and boundaries, checks how agents perform after each milestone, and updates this roster. |
| 3 | **NLTK Expert Agent** | NLTK | Owns all NLTK work: tokenizing, stopwords (stock + domain), `FreqDist`, bigram/trigram collocations and VADER sentiment, in the build pipeline **and** the shared code that runs in Pyodide. |
| 4 | **spaCy Expert Agent** | SPCY | Owns all spaCy work at build time: `en_core_web_sm`, `nlp.pipe` batching, NER (`ORG`/`GPE`/`LOC`), noun chunks, lemmas, dependency patterns and `PhraseMatcher`, all within the build time budget. |
| 5 | **Data Engineer Agent** | DATA | Downloads the job postings and review datasets (HF Parquet), builds the skill vocabulary, samples and cleans it, normalizes company/location/title fields, and owns the JSON output schemas that connect the pipeline to the front end. |
| 6 | **Pyodide (In-Browser Python) Agent** | PYOD | Makes "Find Skills for Job Posting" work: loads Pyodide and nltk, ships the NLTK data files, runs the shared NLTK code in a Web Worker, and keeps the page responsive. |
| 7 | **Front-End & Visualization Agent** | FE | Builds the static site (HTML/CSS/JS): charts for top skills, top words, collocations, companies, locations, job titles and employer sentiment, plus filters, NLTK/spaCy labels on every panel, the "Find Skills for Job Posting" paste box, a Resources page and accessibility. |
| 8 | **Netlify Build & Deploy Agent** | NETL | Owns `netlify.toml`, `requirements.txt`, the Python version, NLTK data download, build caching, the publish folder, headers and deploy previews, and keeps the build fast and green. |
| 9 | **QA & NLP Evaluation Agent** | QA | Tests everything: pytest for the pipeline, schema checks on the JSON, Playwright browser tests on the deployed site, build-vs-browser NLTK consistency, and NLP quality metrics such as VADER vs. star rating. |
| 10 | **Documentation & Report Agent** | DOCS | Writes the README, dataset attribution, the "how NLTK and spaCy are used" explanation, the platform-constraints section and the final project report from the team's outputs and metrics. |

### Roles Deliberately Left Out (Not Needed on Netlify Static + Build + Pyodide)

| Role | Why it is not needed |
|------|----------------------|
| Backend/API developer | There are no request-time servers. Netlify Functions cannot run Python, and we chose not to use JS functions. |
| Database administrator | All data is static JSON on the CDN. |
| Cloud/DevOps for servers or containers | Netlify handles hosting. Build config is covered by NETL. |
| ML model trainer | We use pretrained `en_core_web_sm` and the VADER lexicon. Nothing is trained. |
| Security/auth engineer | No logins and no user data stored. Job descriptions pasted in the browser never leave the browser. |

## Skills Matrix: Who Shares Each Skill

✅ = core skill (owns it or uses it daily), ◐ = working knowledge (needs it to review or integrate).

| # | Skill | ORCH | META | NLTK | SPCY | DATA | PYOD | FE | NETL | QA | DOCS | Shared by |
|---|-------|:----:|:----:|:----:|:----:|:----:|:----:|:--:|:----:|:--:|:----:|-----------|
| S1 | Python 3.12 programming | ◐ | | ✅ | ✅ | ✅ | ✅ | | ✅ | ✅ | | NLTK, SPCY, DATA, PYOD, NETL, QA (+ORCH) |
| S2 | NLTK API: tokenizers, stopwords, `FreqDist`/`ConditionalFreqDist`, collocation finders and measures (PMI, LLR) | | | ✅ | | | ✅ | | | ◐ | ◐ | NLTK, PYOD (+QA, DOCS) |
| S3 | VADER sentiment (`SentimentIntensityAnalyzer`, compound cutoffs, limits of lexicon methods) | | | ✅ | | | ✅ | ◐ | | ✅ | ◐ | NLTK, PYOD, QA (+FE, DOCS) |
| S4 | NLTK data management (`punkt_tab`, `stopwords`, `vader_lexicon`, `NLTK_DATA`, `nltk.data.path`) | | | ✅ | | | ✅ | | ✅ | | | NLTK, PYOD, NETL |
| S5 | spaCy pipelines: `en_core_web_sm`, `nlp.pipe`, `select_pipes`, NER, noun chunks, lemmas, dependency parse, `PhraseMatcher`/`EntityRuler`/`DependencyMatcher` | | | ◐ | ✅ | | | | | ◐ | ◐ | SPCY (+NLTK, QA, DOCS) |
| S6 | Text cleaning and normalization (HTML/bullets/URLs, casing, tech tokens like `C++`, company-name normalization) | | | ✅ | ✅ | ✅ | ◐ | | | | | NLTK, SPCY, DATA (+PYOD) |
| S7 | NLTK ↔ spaCy handoff (spaCy lemmas and noun chunks feeding NLTK `FreqDist` and collocations) | ◐ | | ✅ | ✅ | | | | | ◐ | ◐ | NLTK, SPCY (+ORCH, QA, DOCS) |
| S8 | Build/browser parity: one shared `nlp_core` module and stopword lists used by both the build and Pyodide | ◐ | | ✅ | | | ✅ | | | ✅ | | NLTK, PYOD, QA (+ORCH) |
| S9 | pandas + pyarrow, reading HF Parquet by column, seeded sampling | | | | | ✅ | | | ◐ | ◐ | | DATA (+NETL, QA) |
| S10 | Dataset licensing and attribution (CC BY-SA 4.0, Apache-2.0, citing originals) | ◐ | | | | ✅ | | ◐ | | | ✅ | DATA, DOCS (+ORCH, FE) |
| S11 | JSON data contract: file names, schemas, size budget (< 1 MB per file) | ✅ | | ✅ | ✅ | ✅ | ✅ | ✅ | | ✅ | ◐ | ORCH, NLTK, SPCY, DATA, PYOD, FE, QA (+DOCS) |
| S12 | Pyodide runtime: `loadPackage`/`micropip`, virtual filesystem, Web Workers, startup time and download size | | | ◐ | | | ✅ | ✅ | ◐ | ◐ | | PYOD, FE (+NLTK, NETL, QA) |
| S13 | Static front end: semantic HTML, CSS, vanilla JS or a light framework (Vite), `fetch` of static JSON | | | | | | ◐ | ✅ | ◐ | ◐ | | FE (+PYOD, NETL, QA) |
| S14 | Data visualization (Chart.js / Vega-Lite), entity and skill highlighting (displaCy-style) | | | | ◐ | | | ✅ | | | ◐ | FE (+SPCY, DOCS) |
| S15 | Web accessibility and responsive design | | | | | | | ✅ | | ✅ | | FE, QA |
| S16 | Netlify platform: `netlify.toml`, `PYTHON_VERSION`/`runtime.txt`, `requirements.txt`, publish dir, headers, build cache, deploy previews | ◐ | | | | | ◐ | | ✅ | ◐ | ◐ | NETL (+ORCH, PYOD, QA, DOCS) |
| S17 | Platform constraints: no Python in Functions; no spaCy in Pyodide; build time limit | ✅ | ✅ | ◐ | ✅ | | ✅ | | ✅ | | ✅ | ORCH, META, SPCY, PYOD, NETL, DOCS (+NLTK) |
| S18 | Build performance budgeting (sample size, disabled pipes, caching, target under 5 min) | ◐ | | ◐ | ✅ | ✅ | | | ✅ | | | SPCY, DATA, NETL (+ORCH, NLTK) |
| S19 | Automated testing: pytest (pipeline units, JSON schema validation) | | | ◐ | ◐ | ◐ | | | | ✅ | | QA (+NLTK, SPCY, DATA) |
| S20 | Browser end-to-end testing: Playwright against deploy previews, including the Pyodide panel | | | | | | ◐ | ◐ | | ✅ | | QA (+PYOD, FE) |
| S21 | NLP evaluation: skill-extraction precision/recall, VADER vs. `overall_rating` correlation (reviews), NER spot-check precision, collocation sanity review | | | ✅ | ✅ | | | | | ✅ | ◐ | NLTK, SPCY, QA (+DOCS) |
| S22 | Git/GitHub workflow: branches, commits, pushes to `main`, which triggers Netlify | ✅ | ◐ | | | | | | ✅ | ◐ | ◐ | ORCH, NETL (+META, QA, DOCS) |
| S23 | Planning and task breakdown, dependency ordering, handoffs, milestone acceptance criteria | ✅ | ✅ | | | | | | | | | ORCH, META |
| S24 | Agent design: role prompts, tool permissions, scope boundaries, performance review of agents | ◐ | ✅ | | | | | | | | | META (+ORCH) |
| S25 | Technical writing (README, report, inline docs) | ◐ | ✅ | | | | | | | | ✅ | DOCS, META (+ORCH) |

### Skills Count per Agent (Core ✅ / Working ◐)

| Agent | Core | Working | Most important skills |
|-------|-----:|--------:|-----------------------|
| ORCH | 4 | 8 | S11 data contract, S17 constraints, S22 Git, S23 planning |
| META | 4 | 1 | S17 constraints, S23 planning, S24 agent design, S25 writing |
| NLTK | 9 | 5 | S2, S3, S4, S6, S7, S8, S11, S21 |
| SPCY | 8 | 2 | S5, S6, S7, S17, S18, S21 |
| DATA | 6 | 1 | S6, S9, S10, S11, S18 |
| PYOD | 8 | 4 | S2, S3, S4, S8, S12, S17 |
| FE | 5 | 3 | S11, S12, S13, S14, S15 |
| NETL | 6 | 3 | S4, S16, S17, S18, S22 |
| QA | 8 | 8 | S3, S8, S11, S15, S19, S20, S21 |
| DOCS | 3 | 9 | S10, S17, S25 |

## Shared Skills That Need One Owner

Skills held by three or more agents are where integration bugs tend to happen. Each one has a single owner who keeps the source of truth:

| Shared skill | Owner (source of truth) | Artifact |
|--------------|-------------------------|----------|
| S11 JSON data contract | ORCH approves; DATA maintains | `pipeline/schemas/*.json` (JSON Schema) |
| S8 Build/browser parity | NLTK | `pipeline/nlp_core.py` (pure Python, NLTK only, importable in Pyodide) + `domain_stopwords.txt` |
| S4 NLTK data | NETL for build; PYOD for browser | build: `nltk_data/` from the build command; browser: `site/py/nltk_data.zip` (only `corpora/stopwords/english`; the browser needs no punkt or VADER) |
| S17 Platform constraints | ORCH | "Locked Decisions" section above + [04-netlify-deployment.md](04-netlify-deployment.md) |
| S16 Netlify config | NETL | `netlify.toml`, `requirements.txt` |
| S21 NLP evaluation | QA | `site/data/eval.json` + report section |

## How the Agents Work Together (Design → Build → Test → Deploy)

| Phase | Lead | Contributors | Exit criteria |
|-------|------|--------------|---------------|
| 0. Team setup | META | ORCH | Each agent has a prompt, tools and scope that match this roster |
| 1. Design | ORCH | DATA, NLTK, SPCY, FE, PYOD, NETL | JSON schemas frozen; wireframe of the pages; repo layout agreed |
| 2. Data | DATA | NETL | Sampled, cleaned postings and reviews load from HF Parquet in the build in under 2 minutes |
| 3. NLP pipeline | NLTK + SPCY | DATA | `build_data.py` writes every JSON file in the contract, locally in under 5 minutes |
| 4. Front end | FE | PYOD | Static pages render all charts from the JSON. "Find Skills for Job Posting" returns skills found, top words and collocations for pasted text in the browser. |
| 5. Netlify | NETL | ORCH | Push to `main` → green Netlify build → live URL. Deploy previews work. |
| 6. Test & evaluate | QA | NLTK, SPCY, PYOD, FE | pytest and Playwright pass; build/browser NLTK output matches on fixtures; evaluation metrics recorded |
| 7. Document | DOCS | all | README, attribution and final report with metrics and the platform-constraints explanation |
| 8. Retrospective | META | ORCH | Roster and prompts updated for the next iteration |
