# Build Prompt for the Agent Team

Paste the prompt below into Claude Code, either in a session started with `claude --agent orchestrator` or in a normal session.

---

@agent-orchestrator Have the team build the **Job Posting Skills Finder** app and make it deploy-ready for Netlify.

## What the app does

The app analyzes **LinkedIn job postings**. It shows:

- the most requested skills;
- the most common words and two- and three-word phrases (collocations);
- the companies, locations and job titles;
- employer sentiment for those companies, from **Glassdoor reviews**.

A **"Find Skills for Job Posting"** box lets a visitor paste the text of any job description. NLTK then finds its skills live in the browser.

## Before you start

Every expert must read its `knowledge/<agent>/` folder first.

Follow the locked decisions in `CLAUDE.md`:

- Everything runs on Netlify.
- NLTK and spaCy run over the job postings at build time and write static JSON.
- VADER runs over the reviews at build time.
- In the browser, only NLTK runs, via Pyodide.
- The visitor pastes text. The app never fetches URLs.
- `pipeline/nlp_core.py` is shared by the build and the browser.

Use `docs/01-nltk.md`, `docs/02-spacy.md`, `docs/03-dataset.md` and `docs/04-netlify-deployment.md` for the research behind each part.

## Each expert's part

### Data engineer (Dana)
**Job postings (primary).** Download the postings Parquet from Hugging Face `datastax/linkedin_job_listings`:
- 2 shards, no login;
- only the needed columns: `job_id`, `company_name`, `title`, `location`, `description`, `skills_desc`.

Make a seeded sample (`random_state=42`):
- 10,000 postings for NLTK;
- a 2,000-posting subset for spaCy, with descriptions truncated to 5,000 characters.

Clean the text: HTML remnants, bullets, URLs.

**Reviews (secondary).** Download the reviews Parquet from `sohaibmalik/glassdoor_reviews`, and sample about 20,000 reviews. Prefer reviews of companies that also appear in the postings, joined on a normalized company name.

**Fallback.** Commit small fallback samples of both datasets so the build still works offline.

**Skill vocabulary.** Build `pipeline/patterns/skills.txt`:
- seed it from `lukebarousse/data_jobs`;
- add general skills such as customer service, communication, project management and patient care;
- add NLTK collocations that a human has checked.

Then write `site/data/skill_vocab.json`.

**Pipeline and outputs.**
- Normalize `company_name`, `location` and `title`.
- Write the JSON schemas in `pipeline/schemas/`.
- Write `meta.json` with the source links, licenses (postings are CC BY-SA 4.0), row counts and stage timings.
- Own `pipeline/build_data.py`, which runs the NLTK and spaCy stages at Netlify build time and saves every result as static JSON in `site/data/`.
- Also write `companies.json`, `locations.json` and `titles.json`.

### NLTK expert (Nell)
Write the NLTK part in `pipeline/nlp_core.py` and `pipeline/nltk_stage.py`:
- **Tokenizing:** a `RegexpTokenizer` that keeps tokens like `C++`, `C#`, `.NET` and `Node.js` whole.
- **Stopwords:** the stock English stopwords plus a job-posting domain stoplist, for example "experience", "team", "role", "required", "preferred" and "equal opportunity employer".
- **Frequencies:** `FreqDist` term counts and document frequency, meaning the share of postings that mention each word.
- **Collocations:** bigram and trigram phrases with `from_documents`, a frequency filter, and LLR ranking with PMI as a second view, such as "machine learning", "project management" and "customer service".
- **Sentiment:** VADER on the **Glassdoor reviews** only (`headline`, `pros`, `cons`), averaged per matched company and per star rating. Do not run VADER on postings, because job ads are uniformly upbeat.
- **Browser skill matching:** `nlp_core.analyze(text, skill_vocab)` uses an `MWETokenizer` loaded with the multi-word skills. It returns the skills found, top words, top bigrams and trigrams, and a word count. It uses only the standard library and nltk, pinned to `nltk==3.9.4`, so the same code runs in the browser.

Outputs: `top_words.json`, `collocations.json` and `sentiment.json`.

### spaCy expert (Lexi)
Write the spaCy part in `pipeline/spacy_stage.py` with `en_core_web_sm` 3.8.0, using `nlp.pipe` and only the pipeline parts each step needs:
- **Skills:** an `EntityRuler`/`PhraseMatcher` placed before `ner`, with a custom `SKILL` label built from `skills.txt`. "Python" and "AWS" should become `SKILL`, not `ORG`. Count the postings per skill with NLTK `FreqDist`.
- **Skills in context:** dependency patterns such as "experience **with** X" and "proficient **in** X", expanded with `token.conjuncts` (so "Python, SQL and Tableau" gives all three). Tag each skill as required or preferred from sentence cues.
- **Entities:** `ORG`, `GPE` and `LOC` mentioned in the descriptions.
  - Filter out `ORG`s that are really skills.
  - Report how often an `ORG` matches the posting's own `company_name`.
  - Never output `PERSON`.
- **Noun chunks:** lemmatized candidate skill phrases, such as "data visualization tools", counted with NLTK `FreqDist`.
- **Job titles (optional):** an `EntityRuler` `JOB_TITLE` pattern, checked against the `title` column.

Outputs:
- `skills.json`, `skills_in_context.json`, `entities.json` and `noun_chunks.json`;
- `samples.json`: about 20 short posting excerpts in displaCy manual format, labeled `ORG`, `GPE`, `LOC` and `SKILL`, for entity highlighting.

### Pyodide engineer (Piper)
Build the **"Find Skills for Job Posting"** feature so NLTK runs live in the browser. The visitor copies the **text** of a job description they found and pastes it into a field.

The app **never fetches URLs**:
- browsers block cross-site fetches (CORS);
- job sites block scraping;
- if the input starts with `http`, ask the visitor to paste the description text instead.

How it runs:
- Load Pyodide v314.0.8 from the jsDelivr CDN inside a module Web Worker, only on first use.
- Load `nltk`, and unpack a small `site/py/nltk_data.zip` (English stopwords only).
- Fetch `/data/skill_vocab.json`.
- Run the copied `site/py/nlp_core.py`.
- Return the skills found, top words, top phrases and word count as JSON.

Requirements:
- The page must never freeze.
- The pasted text never leaves the browser.
- Make the UI say clearly that spaCy results are only shown for the dataset, because spaCy cannot run in the browser.

### Front-end developer (Iris)
Build one clean, accessible static web app in `site/` with plain HTML, CSS, JavaScript and Chart.js. It reads only the JSON contract. Views:
1. Overview
2. Top skills
3. Skills in context
4. Words and phrases
5. Companies, with employer sentiment from reviews where there are at least 30 matched reviews
6. Locations
7. Job titles
8. Entity highlights
9. **Find Skills for Job Posting**

For the "Find Skills for Job Posting" box:
- the label is "Paste the job description text";
- the button is "Find skills";
- show the skills as chips, plus top words and phrases;
- optionally, show "top skills in our dataset this posting doesn't mention".

Clear labels:
- Label every panel **"NLTK"**, **"spaCy"** or **"spaCy + NLTK"**, using a badge from the JSON `library` field plus a one-line note, so it is clear which library produced each result.
- Show the frequency-based (NLTK) and syntax-based (spaCy) skill views side by side.

Every chart needs:
- `role="img"`;
- an `aria-label` that states the main finding;
- a "Show data" table.

Render all text with `textContent` only.

### Netlify engineer (Nettie)
Add `netlify.toml` with:
- `PYTHON_VERSION = "3.12"`;
- the build command (download the NLTK data, then `python pipeline/build_data.py --out site/data`);
- `publish = "site"`;
- `NLTK_DATA`;
- a smaller `--sample` for deploy previews;
- cache headers for `/data/*`.

Also add `requirements.txt`:
- pin `nltk==3.9.4`, spaCy 3.8 and the `en_core_web_sm` 3.8.0 wheel URL;
- add pandas and pyarrow.

Use no Netlify Functions. Cache the Parquet downloads between builds. Time each build stage, and keep the full build well under the Netlify build time limit.

### QA and evaluation engineer (Quinn)
Test the app:
- pytest unit tests for `nlp_core` (tokenizer, `C++`/`C#`, multi-word skill matching), the NLTK stage and the spaCy stage;
- schema validation of every `site/data/*.json`;
- a small end-to-end build on 50-row fixtures of postings and reviews;
- a **build ↔ browser parity test**: the same `nlp_core.analyze` output in CPython and in Pyodide under Node;
- Playwright end-to-end tests for:
  - the charts and their NLTK/spaCy badges;
  - the filters;
  - the Resources page;
  - "Find Skills for Job Posting": paste a sample description and expect `sql`, `python` and `power bi`.

Evaluate the NLP and write the results to `site/data/eval.json`:
- **skill extraction:** precision and recall on 30 hand-labeled postings, for the spaCy `SKILL` matcher, the NLTK browser matcher and the dependency patterns;
- **spaCy NER:** precision on 50 hand-labeled posting excerpts, plus the `ORG` vs. `company_name` agreement rate;
- **VADER:** `compound` vs. Glassdoor `overall_rating` (Pearson/Spearman correlation, 3-class accuracy and macro-F1);
- **collocations:** PMI vs. LLR rank correlation.

### Docs writer (Paige)
Write the README:
- what the app does and how NLTK and spaCy split the work;
- an architecture diagram (build-time NLTK + spaCy over postings and VADER over reviews → JSON → static site; browser NLTK via Pyodide);
- run-locally steps;
- **step-by-step Netlify deploy steps**;
- evaluation results taken from `eval.json`;
- data and license attribution: CC BY-SA 4.0 for the postings, with our derived data shared under the same license, plus the reviews and `data_jobs` credits;
- the agent team.

Also write the in-app help text, including how to use "Find Skills for Job Posting".

## Run the experts in parallel

Launch every expert whose inputs are ready at the same time, and only wait when one expert needs another's output.

**Round 1** (no inputs needed), all at once:
- data engineer;
- Netlify engineer;
- front-end developer, building the page against the JSON contract with mock data.

**Round 2** (once the samples and the skill vocabulary exist), all at once:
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
| Libraries and model (official docs) | NLTK (nltk.org, the tokenize, VADER and collocations HOWTOs), spaCy (spacy.io, `en_core_web_sm`, EntityRuler, displaCy) |
| Browser and charts | Pyodide (pyodide.org and its package list), Chart.js |
| Hosting | Netlify (build configuration, Python version) |
| Data and attribution | the LinkedIn postings dataset (Kaggle original, CC BY-SA 4.0, and the Hugging Face mirror), the Glassdoor reviews dataset (Kaggle original and the Hugging Face mirror), `lukebarousse/data_jobs`, the VADER paper citation (Hutto & Gilbert, 2014) |
| Project | the GitHub repository (https://github.com/rediaz75/NLPFinal) and the step-by-step guide (the README's deploy section) |

Take the links from the `knowledge/` notes and `docs/`, so every URL is one the team actually used.

## Prove it works, then ship

1. Run the full build locally with the exact build command from `netlify.toml`, using a clean virtual environment and a small sample.
2. Serve `site/` and run the full test suite against it.
3. Report the build time and the test results.
4. Push everything to main.
