# Build Prompt for the Agent Team

Paste the prompt below into Claude Code, either in a session started with `claude --agent orchestrator` or in a normal session.

---

@agent-orchestrator Have the team build the **Job Posting Skills Finder** app and make it deploy-ready for Netlify.

## What the app does

The app analyzes **Glassdoor employee reviews**. It shows:

- the most common words and two- and three-word phrases (collocations) in the `pros` and `cons` columns;
- the skills, companies, locations and job titles in the reviews;
- sentiment, by company and by star rating.

## Before you start

Every expert must read its `knowledge/<agent>/` folder first.

Follow the locked decisions in `CLAUDE.md`:

- Everything runs on Netlify.
- NLTK and spaCy run at build time and write static JSON.
- In the browser, only NLTK runs, via Pyodide.
- The dataset is `sohaibmalik/glassdoor_reviews`.
- `pipeline/nlp_core.py` is shared by the build and the browser.

Use `docs/01-nltk.md`, `docs/02-spacy.md`, `docs/03-dataset.md` and `docs/04-netlify-deployment.md` for the research behind each part. Where they talk about job postings as the main data, swap in the reviews dataset, as `CLAUDE.md` says.

## Each expert's part

### Data engineer (Dana)
- Download the reviews Parquet from Hugging Face, with no login, reading only the columns the app needs.
- Make a seeded sample (`random_state=42`):
  - about 20,000 reviews for NLTK;
  - a 5,000-review subset for spaCy.
- Commit a small fallback sample of about 2,000 rows, so the build still works offline.
- Normalize `firm`, `location` and `job_title`.
- Write `meta.json`, with the source links, license and row counts.
- Write the JSON schemas in `pipeline/schemas/`.
- Own `pipeline/build_data.py`, which runs the NLTK and spaCy stages at Netlify build time and saves every result as static JSON in `site/data/`.
- Also write `companies.json`, `locations.json` and `titles.json`.

### NLTK expert (Nell)
Write the NLTK part in `pipeline/nlp_core.py` and `pipeline/nltk_stage.py`:
- **Tokenizing:** a `RegexpTokenizer` that keeps tokens like `C++`, `C#` and `.NET` whole.
- **Stopwords:** the stock English stopwords plus a domain stoplist for reviews.
- **Frequencies:** `FreqDist` term and document frequencies, counted separately for `pros` and `cons`.
- **Collocations:** bigram and trigram phrases with `from_documents`, a frequency filter, and LLR ranking with PMI as a second view, such as "work life balance" and "career progression".
- **Sentiment:** VADER on `headline`, `pros` and `cons`, averaged per company and per star rating.

Outputs:
- `top_words.json`, `collocations.json` and `sentiment.json`;
- a `nlp_core.analyze(text)` that uses only the standard library and nltk, pinned to `nltk==3.9.4`, so the same code runs in the browser.

### spaCy expert (Lexi)
Write the spaCy part in `pipeline/spacy_stage.py` with `en_core_web_sm` 3.8.0, using `nlp.pipe` and only the pipeline parts each step needs:
- **Entities:** `ORG`, `GPE` and `LOC`. Compare the `ORG` results with the `firm` column.
- **Skill and job-title tags:** an `EntityRuler`/`PhraseMatcher` with custom `SKILL` and `JOB_TITLE` labels.
  - Skill examples: "Excel", "SQL", "customer service", "project management", "leadership".
  - Job-title examples: "software engineer", "store manager", "sales associate".
- **Noun chunks:** lemmatized candidate skill and topic phrases, counted with NLTK `FreqDist`.
- **Aspects:** dependency-based aspect–opinion pairs, such as "good benefits" (`amod`) and "management is poor" (`acomp`).

Outputs:
- `entities.json`, `skills.json`, `noun_chunks.json` and `aspects.json`;
- `samples.json`: about 30 reviews in displaCy manual format, for entity highlighting.

### Pyodide engineer (Piper)
Make NLTK run live in the browser for an **"Analyze your own review"** box:
- Load Pyodide v314.0.8 from the jsDelivr CDN inside a module Web Worker, only on first use.
- Load `nltk`, and unpack a small `site/py/nltk_data.zip` (stopwords and VADER lexicon).
- Run the copied `site/py/nlp_core.py`.
- Return tokens, top words, bigrams and VADER scores as JSON.
- The page must never freeze.
- Make the UI say clearly that spaCy results are only shown for dataset samples, because spaCy cannot run in the browser.

### Front-end developer (Iris)
Build one clean, accessible static web app in `site/` with plain HTML, CSS, JavaScript and Chart.js. It reads only the JSON contract. Views:
1. Overview
2. Top words and phrases (pros vs. cons)
3. Skills
4. Companies
5. Locations
6. Job titles
7. Sentiment by star rating
8. Entity highlights
9. Analyze your own review

Clear labels:
- Label every panel **"NLTK"** or **"spaCy"**, using a badge plus a one-line note, so it is clear which library produced each result.
- Mark combined results, like counted noun chunks, as **"spaCy + NLTK"**.

Every chart needs:
- `role="img"`;
- an `aria-label` that states the main finding;
- a "Show data" table.

Render review text with `textContent` only.

### Netlify engineer (Nettie)
Add `netlify.toml` with:
- `PYTHON_VERSION = "3.12"`;
- the build command (download NLTK data, then `python pipeline/build_data.py --out site/data`);
- `publish = "site"`;
- `NLTK_DATA`;
- cache headers for `/data/*`.

Also add `requirements.txt`:
- pin `nltk==3.9.4`, spaCy 3.8 and the `en_core_web_sm` 3.8.0 wheel URL;
- add pandas and pyarrow.

Use no Netlify Functions. Time each build stage, and keep the full build well under the Netlify build time limit.

### QA and evaluation engineer (Quinn)
Test the app:
- pytest unit tests for `nlp_core`, the NLTK stage and the spaCy stage;
- schema validation of every `site/data/*.json`;
- a small end-to-end build on a 50-row fixture;
- a **build ↔ browser parity test**: the same `nlp_core` output in CPython and in Pyodide under Node;
- Playwright end-to-end tests for the charts, filters, the Resources page and the review box.

Evaluate the NLP and write the results to `site/data/eval.json`:
- VADER `compound` vs. `overall_rating`: Pearson/Spearman correlation, plus 3-class accuracy and macro-F1;
- spaCy NER precision on 50 hand-labeled reviews;
- PMI vs. LLR rank correlation for the collocations.

### Docs writer (Paige)
Write the README:
- what the app does and how NLTK and spaCy split the work;
- an architecture diagram (build-time NLTK + spaCy → JSON → static site; browser NLTK via Pyodide);
- run-locally steps;
- **step-by-step Netlify deploy steps**;
- evaluation results taken from `eval.json`;
- data and license attribution;
- the agent team.

Also write the in-app help text.

## Run the experts in parallel

Launch every expert whose inputs are ready at the same time, and only wait when one expert needs another's output.

**Round 1** (no inputs needed), all at once:
- data engineer;
- Netlify engineer;
- front-end developer, building the page against the JSON contract with mock data.

**Round 2** (once the sample exists), all at once:
- NLTK expert;
- spaCy expert.

**Round 3**, all at once:
- Pyodide engineer, as soon as `nlp_core.py` is ready;
- front-end developer, wiring in the real JSON;
- QA engineer, writing tests.

**Peer reviews**, run in parallel too:
- the NLTK expert reviews the spaCy stage, and the spaCy expert reviews the NLTK stage;
- the Pyodide engineer reviews the front-end worker wiring;
- the Netlify engineer reviews `build_data.py` for build time;
- the meta-agent checks that each expert followed its knowledge notes.

## Resources page

Add a Resources page (`site/resources.html`) and link to it from the app's header and footer. It must list every link the project relies on:

| Group | Links |
|---|---|
| Libraries and model (official docs) | NLTK (nltk.org, the VADER and collocations HOWTOs), spaCy (spacy.io, `en_core_web_sm`, displaCy) |
| Browser and charts | Pyodide (pyodide.org and its package list), Chart.js |
| Hosting | Netlify (build configuration, Python version) |
| Data and attribution | the Hugging Face dataset and the original Kaggle dataset, the VADER paper citation (Hutto & Gilbert, 2014) |
| Project | the GitHub repository (https://github.com/rediaz75/NLPFinal) and the step-by-step guide (the README's deploy section) |

Take the links from the `knowledge/` notes and `docs/`, so every URL is one the team actually used.

## Prove it works, then ship

1. Run the full build locally with the exact build command from `netlify.toml`, using a clean virtual environment and a small sample.
2. Serve `site/` and run the full test suite against it.
3. Report the build time and the test results.
4. Push everything to main.
