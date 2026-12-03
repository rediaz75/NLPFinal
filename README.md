# Job Posting Skills Finder

An NLP final project that shows what LinkedIn job postings ask for, using **both NLTK and spaCy**:

- the most requested skills, found two ways (frequency-based with NLTK, syntax-based with spaCy);
- the most common words and two- and three-word phrases (collocations);
- the companies, locations and job titles;
- employer sentiment for those companies, from Glassdoor reviews (VADER);
- **Find Skills for Job Posting**: paste any job description and NLTK finds its skills live in your browser.

The app is a static site plus a Python build step, deployed **only on Netlify**. There are no servers, no APIs and no Netlify Functions.

**Live demo:** TBD. Add the Netlify URL here after the first deploy (see [Deploy to Netlify](#deploy-to-netlify)).

## How it works

```
                       Netlify build (Python 3.12)                                Netlify CDN              Your browser
 ┌───────────────────────────────────────────────────────────────────────┐   ┌──────────────┐   ┌──────────────────────────────┐
 │ LinkedIn job postings (HF Parquet, 10,000 sampled)                     │   │ site/         │   │ index.html + app.js           │
 │   ├─ NLTK: tokens, stopwords, FreqDist, collocations (LLR, PMI),       │   │  index.html   │   │  reads data/*.json → charts   │
 │   │        skill matching (MWETokenizer)                ───────────────┼──▶│  data/*.json  │──▶│                              │
 │   └─ spaCy en_core_web_sm (2,000 of them): SKILL EntityRuler, NER,     │   │  py/          │   │ worker.mjs (Web Worker)       │
 │        noun chunks, lemmas, "experience with X" dependency patterns    │   │   nlp_core.py │   │  Pyodide 314.0.8 + NLTK 3.9.4 │
 │ Glassdoor reviews (HF Parquet, 20,000 sampled)                         │   │   nltk_data   │   │  runs nlp_core.analyze() on   │
 │   └─ NLTK VADER: employer sentiment per company                        │   │   .zip        │   │  the text you paste           │
 └───────────────────────────────────────────────────────────────────────┘   └──────────────┘   └──────────────────────────────┘
```

| Part | Library | Where it runs |
|------|---------|---------------|
| Top words, phrases (collocations) | NLTK: `RegexpTokenizer`, stopwords, `FreqDist`, `BigramCollocationFinder`/`TrigramCollocationFinder` (LLR, PMI) | Build |
| Skills, frequency-based | NLTK: `MWETokenizer` against `skill_vocab.json` | Build and browser |
| Skills, syntax-based | spaCy `EntityRuler` (`SKILL`, placed before `ner`), counted with NLTK `FreqDist` | Build |
| Skills in context | spaCy dependency patterns ("experience **with** X", "proficient **in** X") with conjuncts | Build |
| Entities, noun phrases | spaCy NER (`ORG`, `GPE`, `LOC`; never `PERSON`), noun chunks, lemmas | Build |
| Employer sentiment | NLTK VADER on Glassdoor review text (never on postings) | Build |
| Find Skills for Job Posting | The same `pipeline/nlp_core.py`, run in Pyodide | Browser |

spaCy never runs in the browser, because it is not in Pyodide's package list (https://pyodide.org/en/stable/usage/packages-in-pyodide.html). The app says so next to the paste box. Every panel shows a badge (**NLTK**, **spaCy** or **spaCy + NLTK**) taken from the `library` field of its JSON file.

**Parity.** `pipeline/nlp_core.py` uses only the standard library and `nltk==3.9.4`, the version Pyodide 314.0.8 ships. The build copies it to `site/py/`. A test runs it in Pyodide under Node and checks that the output equals the CPython output.

### Using Find Skills for Job Posting

1. Open a job posting on any job site and copy the **text** of the description. Links don't work: browsers block cross-site requests, and job sites block scraping.
2. Open the **Find Skills for Job Posting** tab, paste the text into **Paste the job description text**, and select **Find skills**.
3. The first run downloads Python and NLTK (a few MB) and can take up to a minute. Later runs take about a second. The page stays responsive because Python runs in a Web Worker. Your text never leaves your browser.

You see the skills found (as chips), the top words, the top phrases, the word count, and the most requested skills in the dataset that the posting doesn't mention.

## Run locally

You need Python 3.12 and, for the browser tests, Node 22.

```bash
python3.12 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt                     # requirements.txt + pytest, Playwright, ruff
python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon
export NLTK_DATA=$PWD/nltk_data

# Small, fast build (about 1 minute; downloads ~375 MB of Parquet once into build/cache/)
python pipeline/build_data.py --sample 2000 --spacy-sample 400 --reviews 5000 --out site/data
# Full build, same as production (about 2.5 minutes after the download)
python pipeline/build_data.py --out site/data
# Offline: use the committed 1,000-posting / 2,000-review fallback samples
python pipeline/build_data.py --offline --sample 1000 --spacy-sample 300 --reviews 2000 --out site/data

python -m http.server -d site 8000                       # open http://localhost:8000
```

Tests:

```bash
pytest -q -m "not slow"                                  # unit, schema, small build, CPython parity
(cd tests/parity && npm install)                         # once: the pyodide npm package
NODE_USE_ENV_PROXY=1 pytest -q -m slow --tracing off     # Playwright e2e + Pyodide-under-Node parity
```

`NODE_USE_ENV_PROXY=1` is only needed behind an HTTPS proxy. Set `SITE_URL=https://<your-site>.netlify.app` to run the e2e tests against a deploy.

To rebuild the skill vocabulary (`pipeline/patterns/skills.txt`), run `python pipeline/make_skill_vocab.py`, then `python tests/parity/make_expected.py`.

## Deploy to Netlify

The repository is ready to deploy: `netlify.toml` holds the whole configuration.

1. Push the repository to GitHub (it lives at https://github.com/rediaz75/NLPFinal).
2. Sign in at https://app.netlify.com and choose **Add new project → Import an existing project → GitHub**. Pick the repository and the `main` branch.
3. Leave the build settings empty. Netlify reads them from `netlify.toml` ("settings specified in `netlify.toml` override any corresponding settings in the Netlify UI", https://docs.netlify.com/build/configure-builds/file-based-configuration/):
   - build command: download the NLTK data, then `python pipeline/build_data.py --out site/data`;
   - publish directory: `site`;
   - `PYTHON_VERSION = "3.12"` and `NLTK_DATA` in `[build.environment]`;
   - `requirements.txt` at the root is installed automatically (https://docs.netlify.com/build/configure-builds/manage-dependencies/).
4. Select **Deploy**. The first build installs spaCy and the model (about 30 seconds locally), downloads about 375 MB of Parquet from Hugging Face, and runs the NLP (about 2.5 minutes locally). The deploy log shows one `stage … done in …s` line per stage, and `site/data/meta.json` stores the timings.
5. Open the site URL and check the **Overview** tab and **Find Skills for Job Posting**.
6. Pull requests get **Deploy Previews** with a smaller sample (`[context.deploy-preview]`, about 1 minute).
7. Optional: in **Domain management**, set a custom domain.

Notes:
- No secrets or environment variables are needed; the datasets are public.
- The build caches the Parquet files in `$NETLIFY_CACHE_DIR/hf-parquet`. Check the second deploy log for `cache hit` lines. If none appear, the build still works; it just downloads again.
- A production build (`CONTEXT=production`) fails loudly if Hugging Face can't be reached, instead of publishing the small fallback sample. Set `ALLOW_FALLBACK=1` to override.
- There are no Netlify Functions. Python is not a Functions language (https://docs.netlify.com/build/functions/overview/).

## Data and licenses

- **Job postings (primary):** "LinkedIn Job Postings (2023–2024)" by Arsh Koneru et al., Kaggle (https://www.kaggle.com/datasets/arshkon/linkedin-job-postings), **CC BY-SA 4.0** (https://creativecommons.org/licenses/by-sa/4.0/). The build reads the Hugging Face mirror `datastax/linkedin_job_listings`. We sampled, cleaned and aggregated it. **ShareAlike:** the derived data in `site/data/` (statistics plus about 20 short excerpts in `samples.json`) and the fallback samples in `data/` are shared under CC BY-SA 4.0.
- **Employer reviews (secondary, sentiment only):** "Glassdoor Job Reviews" by David Gauthier, Kaggle (https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews), via the Hugging Face mirror `sohaibmalik/glassdoor_reviews` (Apache-2.0 tag).
- **Skill vocabulary seed:** `lukebarousse/data_jobs` by Luke Barousse (https://hf.co/datasets/lukebarousse/data_jobs), Apache-2.0.
- **VADER:** Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. Eighth International Conference on Weblogs and Social Media (ICWSM-14). Ann Arbor, MI, June 2014.
- **Libraries:** NLTK (Apache-2.0), spaCy and `en_core_web_sm` (MIT), Pyodide (MPL-2.0), Chart.js (MIT).

The app's **Resources** page (`site/resources.html`) lists every link the project relies on.

## Evaluation

The full write-up (methods, results, discussion) is in [docs/report.md](docs/report.md).

All numbers come from `site/data/eval.json` (seed 42; 10,000 postings for NLTK, 2,000 for spaCy, 20,000 reviews).

> **Gold labels are agent-labeled.** The skill and NER gold sets in `tests/fixtures/` were labeled by the project's QA agent, which could not see any extractor output. They have **not** been checked by a human and need a human spot-check before the numbers are quoted as final. The collocation precision@20 judgments are agent-judged too.

**Skill extraction**: 30 posting excerpts, 229 gold skills; 46.7% of the gold skills are in our 378-skill vocabulary.

| Extractor | Precision | Recall | F1 | Recall on in-vocabulary skills |
|-----------|----------:|-------:|---:|-------------------------------:|
| spaCy `SKILL` EntityRuler | 0.6923 | 0.3537 | 0.4682 | 0.7570 |
| NLTK `MWETokenizer` (browser matcher) | 0.6923 | 0.3537 | 0.4682 | 0.7570 |
| spaCy dependency patterns ("experience with X") | 0.1176 | 0.0087 | 0.0163 | 0.0093 |
| Union of all three | 0.6165 | 0.3581 | 0.4530 | 0.7570 |

The spaCy and NLTK dictionary matchers returned identical skill sets on all 30 excerpts. Recall is limited by the vocabulary, not by the matchers.

**spaCy NER**: 50 posting excerpts, 98 gold entities.

| Label | Precision | Recall | F1 |
|-------|----------:|-------:|---:|
| ORG | 0.2727 | 0.5870 | 0.3724 |
| GPE | 0.8108 | 0.6522 | 0.7229 |
| LOC | 0.6667 | 0.3333 | 0.4444 |
| All | 0.4245 | 0.6020 | 0.4979 |

The model card reports ENTS_F 0.84 on OntoNotes (https://spacy.io/models/en#en_core_web_sm); job-posting text is much harder. An `ORG` in the description matched the posting's own `company_name` in 39.21% of 1,969 postings.

**VADER vs. Glassdoor star rating** (20,000 reviews): Pearson r = 0.4503, Spearman ρ = 0.3638. 3-class accuracy 0.6471, macro-F1 0.4355. Mean compound rises with every star: 1★ −0.032, 2★ 0.2959, 3★ 0.4983, 4★ 0.6751, 5★ 0.7509. As a sanity check, pros average 0.6031 and cons −0.0425.

**Collocations**: Spearman correlation of PMI and LLR ranks over the top 100 bigrams: −0.0688. Precision@20 of the LLR list (skill or job-content phrase): 0.40 (agent-judged).

### Findings and limitations

- **Frequency vs. syntax.** The two dictionary matchers (NLTK and spaCy) agree exactly. The spaCy dependency patterns find *where* skills are requested, but they mostly return generic or longer noun phrases ("field", "microsoft office suite"), so they rarely match a canonical skill name.
- **Vocabulary limits recall.** About half of the labeled skills (niche tools, certifications, domain skills) are not in the 378-skill list.
- **NER on postings is hard.** `en_core_web_sm` tags job titles and terms as `ORG` ("program coordinator", "cpap"). It also misparses some list sentences and misses some names, so name masking in excerpts is best-effort.
- **VADER reads Glassdoor "pros" as positive** even in 1–2★ reviews, and "cons" are written in a neutral tone. That is why macro-F1 is low while the ratings still rise with every star.
- **LLR vs. PMI.** LLR surfaces real phrases plus benefits boilerplate. PMI favors rare names and run-together words. Trigram LLR is dominated by strong inner pairs, so trigrams are ranked by frequency.
- **Coverage.** Only 47 of 5,173 posting companies have 30 or more matched reviews (Glassdoor is UK-heavy, LinkedIn is US-heavy).
- **Samples differ.** The two skill views use different samples (10,000 full postings vs. 2,000 postings cut at 5,000 characters).

## Repository layout

```
pipeline/     build_data.py (entry point), load.py, nlp_core.py (shared with the browser), nltk_stage.py,
              spacy_stage.py, evaluate.py, make_skill_vocab.py, domain_stopwords.txt, schemas/, patterns/
site/         index.html, app.js, styles.css, worker.mjs, workerApi.mjs, resources.html, data/*.json, py/
tests/        pytest unit, schema, small build and parity tests; e2e/ Playwright; fixtures/; parity/ (Node + Pyodide)
data/         small fallback samples (CC BY-SA 4.0 / Apache-2.0)
docs/         research (01–04), task-board.md, expert-roster.md, agent-brains.md, build-prompt.md
knowledge/    reference notes from official docs, one folder per agent
netlify.toml, requirements.txt, requirements-dev.txt
```

## Team of agents

The project was planned and built with a team of Claude Code subagents defined in `.claude/agents/`, each with its own knowledge folder in `knowledge/`. See [CLAUDE.md](CLAUDE.md), [docs/expert-roster.md](docs/expert-roster.md) and [docs/agent-brains.md](docs/agent-brains.md).

| Agent | Owns |
|-------|------|
| orchestrator (Atlas) | Plan, delegation, integration, locked decisions ([docs/task-board.md](docs/task-board.md)) |
| meta-agent (Sage) | Agent and skill definitions, team health |
| nltk-expert (Nell) | `nlp_core.py`, `nltk_stage.py`, VADER |
| spacy-expert (Lexi) | `spacy_stage.py` |
| data-engineer (Dana) | Loading, sampling, schemas, `meta.json` |
| pyodide-engineer (Piper) | Web Worker, Pyodide, parity |
| frontend-viz (Iris) | `site/` |
| netlify-engineer (Nettie) | `netlify.toml`, `requirements.txt` |
| qa-evaluator (Quinn) | `tests/`, `eval.json` |
| docs-writer (Paige) | README, in-app help, attribution |

In this build run, the orchestrator wrote the specialists' parts itself, following each specialist's knowledge notes. The specialists did the gold labeling and the five peer reviews. The task board explains why.
