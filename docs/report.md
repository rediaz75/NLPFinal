# Job Posting Skills Finder: Final Project Report

**Course:** Natural Language Processing, final project
**Repository:** https://github.com/rediaz75/NLPFinal
**Live demo:** TBD (see the README's deploy steps)

All numbers in this report come from `site/data/eval.json` and `site/data/meta.json`. They were produced by the local production build of 2026-12-03 (seed 42).

> **Gold labels are agent-labeled.** The skill and NER gold sets (`tests/fixtures/skills_gold.jsonl`, `ner_gold.jsonl`) and the collocation precision@20 judgments were made by the project's QA agent. The agent never saw any extractor output. A human has not checked them yet, so treat every precision and recall figure below as provisional until someone spot-checks it.

## Abstract

The Job Posting Skills Finder reads LinkedIn job postings and shows:
- which skills employers ask for most;
- the most common words and phrases;
- the companies, locations and job titles.

It uses **NLTK** for counting, collocations, sentiment and in-browser skill matching, and **spaCy** for entities, rule-based skill tagging, noun chunks and dependency patterns.

Employer sentiment comes from a second corpus: VADER scores of Glassdoor reviews, matched to the posting companies.

Everything runs on **Netlify**:
- the NLP runs in the Python build step and is saved as static JSON;
- a "Find Skills for Job Posting" box runs NLTK live in the visitor's browser through Pyodide.

Main results:
- The two dictionary-based skill matchers, NLTK and spaCy, agree exactly. They reach precision 0.69 and recall 0.35; recall is limited by the skills vocabulary rather than the matchers.
- VADER correlates with star ratings at Pearson r = 0.45.
- spaCy's small model has low `ORG` precision on posting text (0.27).

## 1. Problem and Goals

Job seekers and students want to know which skills employers ask for. The project goals were to:

1. find the most requested skills, words and phrases in a large set of real job postings;
2. show the companies, locations and job titles they come from;
3. add a signal of how employees feel about those companies;
4. let a visitor paste any job description and see its skills instantly;
5. use **both NLTK and spaCy**, each for what it does best;
6. deploy **only on Netlify**, with no outside servers.

## 2. Data

| Dataset | Role | Size used | License |
|---|---|---|---|
| LinkedIn Job Postings 2023–2024 (Arsh Koneru et al., Kaggle; HF mirror `datastax/linkedin_job_listings`) | Primary: all skills, words, phrases, entities, companies, locations and titles | 123,849 read; 107,766 after cleaning and removing duplicates; **10,000 sampled** for NLTK, the first **2,000** of them for spaCy (cut at 5,000 characters) | CC BY-SA 4.0 |
| Glassdoor Job Reviews (David Gauthier, Kaggle; HF mirror `sohaibmalik/glassdoor_reviews`) | Secondary: employer sentiment only | 838,566 read; 803,611 clean; **20,000 sampled**, 9,352 of them matched to posting companies | Apache-2.0 (HF mirror tag) |
| `data_jobs` (Luke Barousse, Hugging Face) | Seed for the skills vocabulary | n/a | Apache-2.0 |

**Sampling.**
- Postings: a seeded random sample.
- Reviews: reviews from companies that also appear in the postings come first, capped at 200 per company, then a random top-up.

**Company matching.** Company names are matched on a normalized key: lowercase, punctuation and legal suffixes removed, spaces removed.

**Skills vocabulary.** It has **378 skills**:
- `data_jobs` skills that occur at least 20 times, minus ambiguous words;
- a hand-written list of general skills, such as customer service and patient care;
- 17 skills taken from the collocation list.

Because the postings are CC BY-SA 4.0, the derived data the app publishes is shared under the same license.

## 3. System Architecture

```
Netlify build (Python 3.12)                                  Netlify CDN (static)           Visitor's browser
──────────────────────────────────────────────               ────────────────────           ───────────────────────────────
HF Parquet ─► load.py ─► sample + clean                      site/index.html                Web Worker
                 │                                           site/resources.html             └─ Pyodide 314.0.8 (jsDelivr)
                 ├─► NLTK: tokens, FreqDist, collocations ─┐  site/data/*.json  ───────────►      └─ NLTK 3.9.4
                 ├─► spaCy: SKILL ruler, NER, noun chunks, ├─► (15 JSON files)                       └─ nlp_core.analyze(pasted text,
                 │         "experience with X"             │  site/py/nlp_core.py ─────────►             skill_vocab.json)
                 └─► VADER over Glassdoor reviews ─────────┘  site/py/nltk_data.zip (1 KB)
```

- **Build time.** `pipeline/build_data.py` runs every stage, validates each JSON file against its schema in `pipeline/schemas/`, and enforces a 1 MB cap per file.
- **Browser.** spaCy is not in Pyodide's package list, so spaCy results exist only for the dataset. NLTK runs in both places from one shared file, `nlp_core.py`. A parity test checks that the build (CPython) and the browser (Pyodide) produce the same output.
- **Why no server.** Netlify Functions do not run Python. The design needs no server: the NLP runs in the build, and the only live NLP runs in the visitor's browser. Pasted text never leaves the browser, and the app never fetches URLs, because browsers block cross-site fetches (CORS) and job sites block scraping.

## 4. Methods

### 4.1 NLTK (`pipeline/nlp_core.py`, `pipeline/nltk_stage.py`)

- **Cleaning and tokenizing.**
  - HTML, bullets and URLs are removed first.
  - A `RegexpTokenizer` keeps `C++`, `C#`, `.NET` and `Node.js` whole.
  - Each posting is split into *segments* at bullets and sentence ends, so n-grams never cross them.
- **Stopwords.** NLTK's English list plus a job-posting domain list (`pipeline/domain_stopwords.txt`): "experience", "team", "role", "required" and similar.
- **Frequencies.** `FreqDist` term counts and document frequency, meaning the share of postings that mention a word.
- **Collocations.** `BigramCollocationFinder`/`TrigramCollocationFinder.from_documents` over segments, with a frequency filter.
  - Bigrams are ranked by **log-likelihood ratio (LLR)**, with PMI as a second view.
  - Trigrams are ranked by **frequency**, because NLTK's trigram LLR is dominated by any strong pair inside the trigram.
- **Browser skill matching.** An `MWETokenizer` loaded with the multi-word skills merges them into single tokens, and the tokens are matched against the vocabulary. The same function powers "Find Skills for Job Posting".
- **VADER.** `SentimentIntensityAnalyzer` runs on Glassdoor `headline`, `pros` and `cons`. Scores are averaged per matched company and per star rating. VADER is not run on postings, because job ads are uniformly upbeat.

### 4.2 spaCy (`pipeline/spacy_stage.py`, `en_core_web_sm` 3.8.0)

- **SKILL EntityRuler.** It sits before `ner` and uses token patterns built from the vocabulary (`ORTH` for `R` and `C`). This makes "Python" and "AWS" `SKILL` instead of `ORG`. A second ruler after `ner` adds `JOB_TITLE`.
- **Named entities.** `ORG`, `GPE` and `LOC` in descriptions. `ORG`s that are skills are filtered out, and `PERSON` is never published.
- **Noun chunks.** Lemmatized candidate skill phrases, counted with NLTK `FreqDist`.
- **Dependency patterns.** Nouns like {experience, proficiency, knowledge, familiarity, expertise} → `prep` (with/in/of) → `pobj`, expanded with `token.conjuncts`. Each skill is tagged required or preferred from sentence cues.
- **displaCy.** About 20 posting excerpts in displaCy's manual format, with names masked. The front end renders them with `textContent`.

### 4.3 How the Two Libraries Work Together

- spaCy finds structure: entities, `SKILL` spans, noun chunks.
- NLTK counts it: `FreqDist` over spaCy's spans.
- Every panel in the app carries a **NLTK**, **spaCy** or **spaCy + NLTK** badge.
- The *frequency-based* (NLTK) and *syntax-based* (spaCy) skill views are shown side by side.

## 5. Results

**Most requested skills** (spaCy `SKILL`, share of 2,000 postings):

| Skill | Share |
|---|---:|
| communication | 36.7% |
| training | 35.3% |
| leadership | 23.6% |
| compliance | 21.2% |
| sales | 20.8% |
| customer service | 17.0% |
| research | 14.4% |
| collaboration | 13.2% |
| excel | 13.0% |
| marketing | 11.6% |

The NLTK matcher over 10,000 postings gives the same top 10 with shares within about 2 points. For example, communication is at 38.4%.

**Top LLR bigrams:**
- skill phrases: "customer service", "patient care", "supply chain", "registered nurse", "microsoft office";
- boilerplate: "high school", "school diploma", "paid time", "medical dental", "dental vision".

**Top trigrams** (by frequency): "high school diploma", "medical dental vision", "comprehensive benefits package", "employee assistance program", "proven track record". Mostly boilerplate.

**Skills in context** ("experience with X"): excel (42), microsoft office (34), sales (33), powerpoint (23), accounting (22), alongside generic nouns such as "field" and "procedure".

**Job titles and locations:**

| Most common titles | Postings |
|---|---:|
| Registered Nurse | 96 |
| Project Manager | 66 |
| Accountant | 61 |
| Licensed Practical Nurse | 44 |
| Software Engineer | 43 |

| Most common locations | Postings |
|---|---:|
| United States (location unspecified) | 692 |
| New York, NY | 247 |
| Chicago, IL | 150 |
| Houston, TX | 145 |

**Employer sentiment** (20,000 reviews):
- Overall mean compound is 0.5695. 85.3% of reviews are positive and 12.0% negative.
- 47 of the 5,173 posting companies have enough matched reviews (at least 30) to show.
- Highest: Workday (0.767), Salesforce (0.745), Microsoft (0.734).
- Lowest: Wipro (0.379), Equiniti (0.365), McDonald's (0.323).

## 6. Evaluation

**Skill extraction**: 30 posting excerpts, 229 gold skills. 46.7% of the gold skills are in the vocabulary.

| Extractor | Precision | Recall | F1 | Recall on in-vocabulary skills |
|---|---:|---:|---:|---:|
| spaCy `SKILL` EntityRuler | 0.6923 | 0.3537 | 0.4682 | 0.7570 |
| NLTK `MWETokenizer` (browser) | 0.6923 | 0.3537 | 0.4682 | 0.7570 |
| spaCy dependency patterns | 0.1176 | 0.0087 | 0.0163 | 0.0093 |
| Union of all three | 0.6165 | 0.3581 | 0.4530 | 0.7570 |

**spaCy NER**: 50 posting excerpts, 98 gold entities.

| Label | Precision | Recall | F1 |
|---|---:|---:|---:|
| ORG | 0.2727 | 0.5870 | 0.3724 |
| GPE | 0.8108 | 0.6522 | 0.7229 |
| LOC | 0.6667 | 0.3333 | 0.4444 |
| All | 0.4245 | 0.6020 | 0.4979 |

An `ORG` in a description matched the posting's own company in 39.21% of 1,969 postings. The model card reports ENTS_F 0.84 on OntoNotes news and web text.

**VADER vs. Glassdoor star rating** (20,000 reviews):
- Correlation: Pearson r = 0.4503, Spearman ρ = 0.3638.
- 3-class accuracy is 0.6471 and macro-F1 is 0.4355.
- Mean compound rises with every star:

| Stars | 1★ | 2★ | 3★ | 4★ | 5★ |
|---|---:|---:|---:|---:|---:|
| Mean compound | −0.032 | 0.296 | 0.498 | 0.675 | 0.751 |

- Pros average 0.6031 and cons −0.0425.

**Collocations:**
- PMI vs. LLR Spearman over the top 100 bigrams: **−0.0688**. The two measures rank phrases very differently.
- LLR precision@20: 0.40 (agent-judged).

**Software tests:** 87 tests pass. They cover unit, schema, a 50-row end-to-end build, build ↔ browser parity in Pyodide under Node, and Playwright browser tests.

## 7. Discussion and Limitations

- **The vocabulary limits recall, not the matchers.** On skills that are in the vocabulary, recall is 0.76. Overall recall is 0.35 because over half of the labeled skills are niche tools, certifications or domain skills that the list lacks. Growing the vocabulary is the cheapest improvement.
- **NLTK and spaCy agree exactly on dictionary matching.** That is expected, since they share the vocabulary, and it confirms that the browser matcher reproduces the build. spaCy's value lies in what NLTK cannot do: entities, noun chunks and syntax.
- **The dependency patterns fail as a skill extractor** (F1 0.02). The objects of "experience with …" are usually generic or longer noun phrases, such as "field" or "microsoft office suite", which rarely equal a canonical skill name. They still show *where* skills are asked for.
- **Small-model NER struggles on postings.** It tags job titles, abbreviations and benefit words as `ORG` ("Dental", "PTO", "GED"). Company names inside descriptions are often abbreviated or missing. A larger model, or `ORG` patterns built from the company names, would help, but those patterns would make the ORG-vs-company metric circular.
- **VADER and Glassdoor structure.** "Pros" read positive even in 1–2★ reviews, and "cons" are written in a neutral tone. The overall ranking by star rating is right, but the 3-class labels are weak.
- **Collocations surface boilerplate.** LLR finds both real skill phrases and benefits or education boilerplate. A boilerplate stoplist for n-grams would sharpen the phrase view.
- **Coverage of the sentiment join is small.** Only 47 companies qualify, because Glassdoor is UK-heavy and LinkedIn is US-heavy.
- **Samples differ** between views (10,000 full postings vs. 2,000 truncated), so their shares are not directly comparable.
- **Gold labels are agent-made** and need a human spot-check (see the note at the top).

## 8. Deployment and Reproducibility

- **Netlify** runs `pip install -r requirements.txt` on Python 3.12, then:
  ```
  python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon && python pipeline/build_data.py --out site/data
  ```
  It publishes `site/`.
- **Deploy previews** use `--sample 2000 --spacy-sample 400 --reviews 5000`.
- **Local build times.** The production build took 156 s in `build_data.py`. spaCy took 117 s, VADER 11 s and NLTK about 19 s. Peak memory was about 3.2 GB. The first build also downloads about 375 MB of Parquet, which is cached afterwards.
- **Pinned versions:**

| Component | Version |
|---|---|
| Python (build) | 3.12 |
| NLTK | 3.9.4 (matches Pyodide 314.0.8) |
| spaCy | 3.8.18 |
| `en_core_web_sm` | 3.8.0 |
| pandas | 3.1.2 |
| pyarrow | 26.0.1 |

- **Open items before the first deploy:**
  - confirm the Netlify build memory limit;
  - check that the Parquet cache in `$NETLIFY_CACHE_DIR` persists between builds;
  - pin the Hugging Face dataset revision.

## 9. How the Project Was Built: A Team of Claude Code Agents

The project was planned and built with ten Claude Code subagents (`.claude/agents/`): an orchestrator, a meta-agent, and experts for NLTK, spaCy, data, Pyodide, front end, Netlify, QA and docs. Each agent preloads its skills (`.claude/skills/`) and must read its reference notes from the official docs (`knowledge/<agent>/`) before answering. Roles, models and personalities are listed in `docs/agent-brains.md`.

**What actually happened in the build run.** The orchestrator was started as a subagent of another session and had no tool to delegate. It therefore wrote each specialist's part itself, following that specialist's knowledge notes. The specialist agents labeled the gold data and did five read-only peer reviews; their findings were fixed. Every decision the orchestrator made on its own is recorded in `docs/task-board.md`.

To get real delegation next time, run the orchestrator as the main session: `claude --agent orchestrator`.

## 10. Future Work

- Have a human spot-check the gold labels, then grow the skills vocabulary from missed gold skills and reviewed collocations.
- Add an n-gram boilerplate filter (benefits, education, EEO text).
- Try `en_core_web_md`, or company `ORG` patterns, and measure the NER change.
- Compare skills across job-title families and locations, using `ConditionalFreqDist`.
- Deploy to Netlify and add the live URL.

## References

- Bird, S., Klein, E. & Loper, E. *Natural Language Processing with Python* (NLTK). https://www.nltk.org/
- NLTK collocations HOWTO: https://www.nltk.org/howto/collocations.html
- NLTK VADER API: https://www.nltk.org/api/nltk.sentiment.vader.html
- Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. ICWSM-14.
- spaCy: linguistic features https://spacy.io/usage/linguistic-features; rule-based matching https://spacy.io/usage/rule-based-matching; English models https://spacy.io/models/en
- Pyodide: https://pyodide.org/en/stable/ and its package list https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Netlify file-based configuration: https://docs.netlify.com/build/configure-builds/file-based-configuration/
- LinkedIn Job Postings (CC BY-SA 4.0): https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- Glassdoor Job Reviews: https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews
- data_jobs: https://hf.co/datasets/lukebarousse/data_jobs
