# JSON Data Contract (Build → Front End and Pyodide)

Sources: project design docs [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md) §4.3.3, adapted to the review dataset.

All files are written to `site/data/`. Each must stay under about 1 MB. Schemas live in `pipeline/schemas/<file>.schema.json` (JSON Schema draft 2020-12) and QA validates every file against them.

| File | Producer | Shape |
|------|----------|-------|
| `meta.json` | data-engineer | `{dataset, source_urls[], license, sample_size, seed, built_at, versions:{python,nltk,spacy,model}}` |
| `top_words.json` | nltk-expert | `{all:[{term,count,doc_freq}], pros:[...], cons:[...]}` (top 200 each) |
| `collocations.json` | nltk-expert | `{bigrams:[{phrase,freq,llr,pmi}], trigrams:[...]}` for `pros` and `cons` |
| `sentiment.json` | nltk-expert | `{overall:{mean_compound,pos_share,neg_share}, by_rating:[{rating,mean_compound,n}], pearson_r}` |
| `noun_chunks.json` | spacy-expert | `[{phrase,count}]` top 200, lemmatized |
| `entities.json` | spacy-expert | `{ORG:[{text,count}], GPE:[...], LOC:[...]}` (no PERSON) |
| `aspects.json` | spacy-expert | `[{aspect,opinion,count,mean_compound}]` from `amod`/`acomp` patterns |
| `companies.json` | data-engineer (+NLTK, spaCy fields) | `[{firm,reviews,mean_rating,mean_compound,top_words,top_phrases}]` |
| `locations.json` | data-engineer | `[{location,reviews,mean_rating,top_words}]` |
| `titles.json` | data-engineer | `[{job_title,reviews,mean_rating,top_words}]` |
| `samples.json` | spacy-expert | `[{id,text,ents:[{start,end,label}],vader}]`, displaCy `manual=True` format, about 30 reviews |
| `eval.json` | qa-evaluator | metrics for the report |

Rules: UTF-8, `ensure_ascii=False`, numbers rounded to 4 decimals, lists sorted by descending count, stable key order. Changing a schema requires orchestrator approval.
