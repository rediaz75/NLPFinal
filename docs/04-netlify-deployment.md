# 4. Deploying on Netlify: What Runs Where, and the Recommended Architecture

**Bottom line:** Netlify can run Python **during the build**, but **not at request time**. Netlify Functions are TypeScript/JavaScript, plus Go through a deprecated mode. Pyodide can run NLTK in the browser, but **not spaCy**. So both libraries run in the **build step**, write static JSON, and a static front end displays it.

## 4.1 What Netlify Can and Cannot Run

| Where | Python? | NLTK? | spaCy? | Notes |
|-------|---------|-------|--------|-------|
| **Build step** (`netlify.toml` → `[build] command`) | ✅ Yes | ✅ | ✅ | Ubuntu 24.04 build image. Python `3.x`, and you can choose "any official Python version". `requirements.txt` is installed automatically with `pip install`. |
| **Netlify Functions** (serverless, request time) | ❌ No | ❌ | ❌ | Docs offer **TypeScript and JavaScript**. **Go** works only through the **Lambda compatibility mode**, which is deprecated: deploys using it are rejected from **July 1, 2027**. Python is not offered. |
| **Edge Functions** | ❌ No | ❌ | ❌ | They run on Deno (TypeScript/JavaScript). |
| **Browser via Pyodide** (static files served by Netlify) | ✅ (WebAssembly) | ✅ nltk 3.9.4 | ❌ | Pyodide stable is **314.0.8**. spaCy and its compiled dependencies are not built for Pyodide. |

### 4.1.1 Build Step Details

From *Available software at build time* and *Manage build dependencies*:

- Build image: "based on Ubuntu version 24.04 (Noble Numbat)".
- Python: default `3.x`. "Any official Python version". Set it with the build environment variable `PYTHON_VERSION`, with a `runtime.txt` file, or with a `Pipfile`.
- `runtime.txt` must contain "the version number *only*: `x.y`, with no trailing newline". Heroku-style `python-3.12.1` does not work.
- Dependencies: "This creates a `requirements.txt` file that Netlify will use to install your dependencies by running `pip install`."
- If both `requirements.txt` and `Pipfile` exist, `requirements.txt` wins.
- Dependencies are cached between builds, so the first build is slower.
- Node.js 24 is the default, so a JS front-end build (for example Vite) can run in the same build.
- **Build time limit:** Netlify builds have a maximum duration that depends on your plan or team settings. We did not confirm the exact current value in the docs. **Design the NLP step to finish in under about 5 minutes.** Section 4.4 describes a fallback if it gets close.

### 4.1.2 Functions Details (in Case We Need an API)

From *Configuration for functions*:

| Limit | Value |
|-------|-------|
| Memory | 1024 MB default, configurable 1024–4096 MB |
| Synchronous execution limit | **60 seconds** |
| Background execution limit | 15 minutes |
| Scheduled execution limit | 30 seconds |
| Buffered request/response payload | 6 MB (about 4.5 MB for base64 binary) |
| Streamed response payload | 20 MB |

These apply to **JS/TS** functions only. A function could filter or search the precomputed JSON, or store user uploads in Netlify Blobs, but it **cannot import nltk or spacy**. Running Pyodide inside a Node function is technically possible, but it would still lack spaCy, adds a large cold start, and is not worth it.

### 4.1.3 Pyodide Details

- Stable **314.0.8** ships **`nltk` 3.9.4**, `numpy`, `pandas`, `scikit-learn`, `wordcloud`, `matplotlib` and more. Load them with `pyodide.loadPackage()` or `micropip.install()`. Pure-Python wheels from PyPI can also be installed with micropip.
- **spaCy is not in the list**, and neither are `thinc`, `cymem`, `preshed`, `murmurhash` or `blis`. These are C/Cython extensions and would need a Pyodide-specific build. Pyodide PRs that tried, such as #734 "ENH: Add package spaCy" and #4108 "Add spacy and required packages", were **closed**. Issue #4095 "Can you add spacy?" is closed too.
- NLTK *data* (punkt_tab, stopwords, vader_lexicon) is not bundled with the package. In the browser you must fetch the zip files yourself and unpack them into Pyodide's virtual filesystem, or ship a small `nltk_data/` folder as static files and point `nltk.data.path` at it.
- Cost: the Pyodide runtime plus packages is a multi-MB first download, and takes several seconds to start. That is fine for an optional "try it yourself" panel, but wrong for the main dashboard.

## 4.2 Options Compared

| # | Architecture | NLTK + spaCy both used? | Netlify-only? | Interactivity | Verdict |
|---|--------------|------------------------|---------------|---------------|---------|
| A | **Build-time Python → static JSON → static front end** | ✅ both, in the build | ✅ | Filter, sort and drill into precomputed results instantly | **Recommended core** |
| B | A + **Pyodide "Find Skills for Job Posting" panel** (NLTK live in browser; spaCy results only for the dataset) | ✅ (spaCy in build, NLTK in build and browser) | ✅ | Adds live NLTK on pasted text | **Recommended stretch goal** |
| C | Python API hosted elsewhere (Render, Fly.io, HF Spaces) and Netlify front end calling it | ✅ live | ❌ needs a second host | Full live spaCy on any text | Only if live spaCy is a must. Breaks the "Netlify only" spirit. |
| D | Rewrite NLP in JS (compromise, wink-nlp) in Functions | ❌ no NLTK or spaCy | ✅ | Live | **Rejected.** Fails the NLTK + spaCy requirement. |
| E | Python in Netlify Functions | — | — | — | **Not possible** |

## 4.3 Recommended Architecture (A + optional B)

```
GitHub repo (main) ──push──► Netlify build (Ubuntu 24.04)
                              │
                              │ 1. pip install -r requirements.txt   (nltk, spacy, en_core_web_sm wheel, pandas, pyarrow)
                              │ 2. python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon
                              │ 3. python pipeline/build_data.py
                              │      ├─ download HF Parquet (columns subset) → sample N postings
                              │      ├─ spaCy nlp.pipe: lemmas, noun_chunks, ents, dep patterns, PhraseMatcher
                              │      ├─ NLTK: tokenize, stopwords, FreqDist, Bigram/Trigram collocations
                              │      ├─ NLTK VADER on Glassdoor reviews (matched firms)
                              │      └─ write site/data/*.json   (aggregates, small: target < 5 MB total)
                              │ 4. (optional) npm run build  (Vite/React/Svelte, or plain HTML+JS, no build)
                              ▼
                       Netlify CDN serves  site/  (index.html, app.js, data/*.json, [pyodide panel])
                              │
                              ▼
                       Browser: fetch('data/*.json') → charts (Chart.js / Vega-Lite / D3), filters, tables
                                [optional] Pyodide + nltk → live skill matching/FreqDist/collocations on pasted job-description text (no VADER, no URL fetching)
```

### 4.3.1 Suggested Repo Layout

```
netlify.toml
requirements.txt
runtime.txt                # e.g. "3.12" (no newline), or set PYTHON_VERSION in netlify.toml
pipeline/
  build_data.py            # entry point run by the Netlify build
  nltk_stage.py            # tokenize, stopwords, FreqDist, collocations, VADER
  spacy_stage.py           # NER, noun chunks, lemmas, dependency patterns, PhraseMatcher
  skills_list.txt          # seed vocabulary for PhraseMatcher
  domain_stopwords.txt
site/
  index.html
  app.js
  data/                    # generated at build time (gitignored), or committed fallback copy
  pyodide/                 # optional live panel (loads pyodide from CDN + nltk)
docs/                      # this research
```

### 4.3.2 Example `netlify.toml`

```toml
[build]
  command = "python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon && python pipeline/build_data.py --sample 5000 --out site/data"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"
  NLTK_DATA = "/opt/build/repo/nltk_data"
```

`requirements.txt`:

```
nltk>=3.9,<4
spacy>=3.8,<4
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
pandas
pyarrow
```

Check that the spaCy model version matches the installed spaCy minor version, and confirm that `PYTHON_VERSION` has spaCy wheels available before locking it.

### 4.3.3 JSON Outputs: the Contract Between Pipeline and Front End

| File | Produced by | Contents |
|------|-------------|----------|
| `meta.json` | both | dataset name and license, sample size, seed, build time, library versions |
| `top_words.json` | NLTK `FreqDist` on spaCy lemmas | `[{term, count, doc_freq}]` top 200 |
| `collocations.json` | NLTK Bigram/Trigram finders | `{bigrams: [{phrase, freq, llr, pmi}], trigrams: [...]}` |
| `skills.json` | spaCy PhraseMatcher + dependency patterns | `[{skill, postings, by_title: {...}, by_location: {...}, required_share}]` |
| `noun_chunks.json` | spaCy noun chunks → NLTK FreqDist | top candidate skill phrases |
| `companies.json` | dataset `company_name` + spaCy `ORG` ents | `[{company, postings, top_skills, ner_match_rate, vader_mean?}]` |
| `locations.json` | dataset `location` + spaCy `GPE`/`LOC` | `[{location, postings, top_skills}]` |
| `titles.json` | dataset `title` (normalized with lemmas) | `[{title, postings, top_skills}]` |
| `sentiment.json` | NLTK VADER on reviews | per-firm mean compound, pos/neg share, correlation with star rating |
| `samples.json` | both | about 50 example postings with highlighted entities and skills (for a displaCy-style view) |

Keep each file under about 1 MB so the page loads fast. The CDN serves them gzipped.

## 4.4 Risks and Mitigations

| Risk | Mitigation |
|------|-----------|
| Build gets close to Netlify's build time limit | Lower `--sample`. Disable unused spaCy pipes. **Fallback:** run `pipeline/build_data.py` in GitHub Actions or locally, commit `site/data/*.json`, and let the Netlify build only publish (`command = ""`). NLTK and spaCy are still used; only *where* the batch runs changes. |
| HF download slow or unavailable during build | Read only the needed columns. Cache the Parquet file in `$NETLIFY_CACHE_DIR`, or use a Netlify build plugin's cache utils. Keep a committed fallback JSON. |
| `runtime.txt` format mistake | Use `PYTHON_VERSION` in `netlify.toml`, or make `runtime.txt` exactly `3.12` with no newline. |
| spaCy wheel unavailable for the chosen Python | Pin a Python version that spaCy 3.8 publishes wheels for (for example 3.11 or 3.12). |
| Graders want "live" NLP | Add Option B, the Pyodide panel with live NLTK on pasted text. For spaCy, show a precomputed displaCy-style view of sample postings and explain the platform constraint in the report. |
| Lambda compatibility mode deprecation (July 1, 2027) | Not relevant if we use no Go or Lambda functions. Any JS function should use the modern `export default async (req, context)` API. |

## 4.5 Decision

Use **Option A as the core** and **Option B as a stretch goal**. This meets every requirement:

- ✅ Deployed on Netlify only: build step plus CDN, with no second host.
- ✅ Uses **both** NLTK and spaCy, each for what it does best (see [01-nltk.md](01-nltk.md) and [02-spacy.md](02-spacy.md)).
- ✅ Free public data, attributed (see [03-dataset.md](03-dataset.md)).
- ✅ Fast, cheap and robust: the page loads static JSON and needs no server at request time.

## Sources

- Netlify, Available software at build time: https://docs.netlify.com/build/configure-builds/available-software-at-build-time/
- Netlify, Manage build dependencies (Python, `requirements.txt`, `runtime.txt`): https://docs.netlify.com/build/configure-builds/manage-dependencies/
- Netlify, Functions overview: https://docs.netlify.com/build/functions/overview/
- Netlify, Get started with functions (TypeScript, JavaScript, Go tabs): https://docs.netlify.com/build/functions/get-started/
- Netlify, Lambda compatibility (Go; deprecated, July 1, 2027): https://docs.netlify.com/build/functions/lambda-compatibility/
- Netlify, Configuration for functions (limits table): https://docs.netlify.com/build/functions/configuration/
- Netlify, Background functions (15-minute limit): https://docs.netlify.com/build/functions/background-functions/
- Pyodide, Packages built in Pyodide (v314.0.8; nltk 3.9.4; no spaCy): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide GitHub, spaCy PRs and issues: https://github.com/pyodide/pyodide/issues?q=spacy
- NLTK data installation and `NLTK_DATA`: https://www.nltk.org/data.html
