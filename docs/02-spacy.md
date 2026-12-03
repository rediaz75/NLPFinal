# 2. spaCy: What It Does Best for the Skills Finder

spaCy is an industrial-strength NLP library built around **trained pipelines**. One call, `nlp(text)`, runs tokenization, part-of-speech tagging, dependency parsing, lemmatization and named-entity recognition. NLTK *counts*; spaCy *understands structure*. In our app spaCy owns:

- **Who / where / what:** companies (`ORG`), locations (`GPE`, `LOC`) and job titles.
- **Candidate skill phrases:** noun chunks plus a `PhraseMatcher` against a skills list.
- **Normalization:** lemmas, so "developing", "developed" and "develops" all become "develop".
- **Context:** dependency patterns such as "experience **with** X" and "proficient **in** X".

## 2.1 Choosing a Pipeline

| Pipeline | Size (approx.) | Components | Recommendation |
|----------|---------------|------------|----------------|
| `en_core_web_sm` | about 12 MB | tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner | **Default.** Fast on CPU and small enough for a Netlify build. |
| `en_core_web_md` | about 30–40 MB | adds 300-d word vectors | Use only if we want similarity, for example to cluster similar skills. |
| `en_core_web_trf` | several hundred MB | transformer (RoBERTa) | Too heavy for a Netlify build. Not recommended. |

Install it from `requirements.txt` with the direct wheel URL, so no separate `spacy download` step is needed:

```
spacy>=3.8,<4
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```

The model version must match spaCy's minor version. Check <https://spacy.io/models/en> when you pin versions.

## 2.2 Named Entities (NER)

```python
import spacy
nlp = spacy.load("en_core_web_sm")
doc = nlp(description)
orgs   = [e.text for e in doc.ents if e.label_ == "ORG"]
places = [e.text for e in doc.ents if e.label_ in ("GPE", "LOC")]
```

- Labels relevant to us: `ORG` (companies, also tools such as "Microsoft Excel"), `GPE` (cities, states, countries), `LOC` (regions), `MONEY` (salary mentions), `DATE` ("3+ years").
- **Important reality check:** the dataset already has structured `company_name`, `title` and `location` columns. Use those as the **ground truth** for the companies, locations and titles views. Use spaCy NER on the **free-text description** to:
  1. find *other* organizations mentioned, such as clients, partners and tools named as ORGs;
  2. find locations mentioned in the text, such as "travel to Chicago" or "remote within the US";
  3. **evaluate NER**: measure how often spaCy's `ORG` entities in the description match `company_name`. This is a good quantitative result for the report.
- Known weaknesses of the small model: it often tags tech products as `ORG` (for example "Python" or "AWS") and misses lowercase names. Expect noise and filter `ORG` entities against the skills list.
- **Job titles:** spaCy has no `JOB_TITLE` label. Options:
  - use the dataset's `title` column, normalized with lemmas and lowercased;
  - use an `EntityRuler` with patterns such as `[{"LOWER": {"IN": ["senior", "junior", "lead"]}, "OP": "?"}, {"POS": "PROPN", "OP": "*"}, {"LOWER": {"IN": ["engineer", "analyst", "manager", "developer", "scientist", "nurse", "designer"]}}]`.

## 2.3 Noun Chunks: Candidate Skill Phrases

```python
for chunk in doc.noun_chunks:
    chunk.root.lemma_    # head noun, e.g. "experience"
    chunk.text           # e.g. "strong SQL skills"
```

- Noun chunks are base noun phrases taken from the dependency parse. They catch skills as phrases ("data visualization tools", "relational databases") that a plain bigram counter can split or miss.
- Clean each chunk before counting:
  - drop leading determiners and adjectives such as "strong", "excellent" and "proven" using `token.pos_ in {"DET","ADJ"}` plus a small list;
  - lemmatize the rest.
- Count the cleaned chunks with NLTK's `FreqDist`. **This is the natural hand-off point between the two libraries.**

## 2.4 Lemmas

- `token.lemma_` uses part-of-speech (rule- and lookup-based in v3), so "managing" (VERB) becomes "manage" and "databases" becomes "database".
- Feed **lemmas** rather than surface forms into NLTK `FreqDist` and the collocation finders, so counts are not split across inflections.
- Keep `token.text` for case-sensitive tech tokens such as `C++`, `R` and `Go`. A lowercased lemma of "Go" is the verb "go". Only apply lemmas to tokens that are not in the skills list.

## 2.5 Dependency Parsing: Context Patterns

The parser gives each token a `dep_` label and a `head`. The `DependencyMatcher` (or simple tree walking) can extract **skills in context**:

```python
# "experience with Python and SQL", "proficiency in Tableau"
for tok in doc:
    if tok.lemma_ in {"experience", "proficiency", "knowledge", "familiarity", "expertise"}:
        for prep in (c for c in tok.children if c.dep_ == "prep" and c.lower_ in {"with", "in", "of"}):
            for obj in prep.children:
                if obj.dep_ == "pobj":
                    skills = [obj] + list(obj.conjuncts)   # handles "Python and SQL"
```

- `token.conjuncts` expands coordinated lists ("Python, SQL, and Tableau"). Job postings are full of these lists.
- This gives a **higher-precision** skill list than raw frequency. Showing both views is a nice comparison: "frequency-based (NLTK)" vs. "syntax-based (spaCy)".
- Also useful: required vs. preferred, by checking whether a skill's sentence contains "required", "must" or "preferred"/"nice to have".

## 2.6 PhraseMatcher: Dictionary Skill Matching

```python
from spacy.matcher import PhraseMatcher
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")
matcher.add("SKILL", [nlp.make_doc(s) for s in SKILL_LIST])  # e.g. ["python", "sql", "machine learning", "power bi", ...]
for _, start, end in matcher(doc):
    doc[start:end].text
```

- This is fast and exact, and it handles multi-word skills.
- Seed `SKILL_LIST` from one of these sources:
  - the skills tables in the Kaggle LinkedIn download, which come as separate files with skills, industries and benefits per posting. These are coarse categories, so use them as a starting point only;
  - the `job_skills` column in `lukebarousse/data_jobs` (see [03-dataset.md](03-dataset.md));
  - our own NLTK collocation output, after a human review pass.
- Can also be wrapped as an `EntityRuler` so skills appear as a custom `SKILL` entity label next to `ORG` and `GPE` in `displacy` visualizations.

## 2.7 Performance Tips (Matter for a Netlify Build)

- Use `nlp.pipe(texts, batch_size=256)` instead of calling `nlp()` in a loop.
- **Disable components you do not need** for a given pass. For example, use `nlp.select_pipes(disable=["ner"])` when you only need noun chunks; noun chunks need the parser.
- Truncate very long descriptions (for example to the first 5,000 characters). The default `nlp.max_length` is 1,000,000 characters.
- Rough CPU throughput for `en_core_web_sm` is in the thousands of words per second per core. **Process a sample (for example 2,000–10,000 postings) at build time, not all 124k.** See the time budget in [04-netlify-deployment.md](04-netlify-deployment.md).

## 2.8 Not Available in the Browser

spaCy is **not** in the Pyodide package list (stable 314.0.8). Its compiled dependencies (`thinc`, `cymem`, `preshed`, `murmurhash`, `blis`, `srsly`) are also missing. GitHub attempts to add it, such as pyodide/pyodide PR #4108 "Add spacy and required packages", were closed without being merged. **All spaCy processing must happen in Python outside the browser**, which for us means the Netlify build step. See [04-netlify-deployment.md](04-netlify-deployment.md).

## 2.9 Summary: spaCy's Job in the Pipeline

```
description ─► nlp.pipe(...) ─┬─► doc.ents (ORG/GPE/LOC)          → "Companies & places mentioned" view
                              ├─► doc.noun_chunks → clean+lemma   → candidate skill phrases → NLTK FreqDist
                              ├─► token.lemma_                    → normalized tokens → NLTK collocations
                              ├─► dependency patterns + conjuncts → "skills in context" (high precision)
                              └─► PhraseMatcher (SKILL_LIST)      → per-posting skill tags
```

## Sources

- spaCy linguistic features (NER, noun chunks, lemmas, dependency parse): https://spacy.io/usage/linguistic-features
- spaCy rule-based matching (PhraseMatcher, DependencyMatcher, EntityRuler): https://spacy.io/usage/rule-based-matching
- spaCy English models: https://spacy.io/models/en
- spaCy processing pipelines and `nlp.pipe`: https://spacy.io/usage/processing-pipelines
- Pyodide package list (no spaCy): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide spaCy attempts: https://github.com/pyodide/pyodide/issues?q=spacy
