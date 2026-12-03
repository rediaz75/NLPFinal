# JSON Data Contract (Build → Front End and Pyodide)

Sources: project design docs [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md) §4.3.3, [postings-dataset.md](postings-dataset.md), [reviews-dataset.md](reviews-dataset.md).

All files are written to `site/data/`. Each must stay under about 1 MB. Schemas live in `pipeline/schemas/<file>.schema.json` (JSON Schema draft 2020-12), and QA validates every file against them. Every file has a `"library"` field: `"nltk"`, `"spacy"` or `"spacy+nltk"`. The front end uses it for the badge on each panel.

| File | Producer | Library | Shape |
|------|----------|---------|-------|
| `meta.json` | data-engineer | n/a | `{datasets:[{name,url,license,rows_used}], seed, built_at, versions:{python,nltk,spacy,model}, timings, skill_vocab_size, schema_version}` |
| `top_words.json` | nltk-expert | nltk | `{all:[{term,count,doc_freq}]}` top 200 over posting descriptions |
| `collocations.json` | nltk-expert | nltk | `{bigrams:[{phrase,freq,llr,pmi}], trigrams:[...]}` |
| `skills.json` | spacy-expert (+nltk counts) | spacy+nltk | `[{skill,postings,share}]` from `SKILL` matches, document frequency counted with `FreqDist` |
| `skills_in_context.json` | spacy-expert | spacy | `[{skill,count,example}]` from "experience **with** X", "proficient **in** X" dependency patterns (+ `conjuncts`) |
| `skill_vocab.json` | data-engineer | n/a | `{skills:[...]}` the flat list for the browser |
| `noun_chunks.json` | spacy-expert | spacy+nltk | `[{phrase,count}]` top 200, cleaned and lemmatized, counted with `FreqDist` |
| `entities.json` | spacy-expert | spacy | `{ORG:[{text,count}], GPE:[...], LOC:[...]}` mentioned in descriptions (no PERSON), plus `org_matches_company_rate` |
| `companies.json` | data-engineer (+fields) | mixed | `[{company,postings,top_skills,review_sentiment:{mean_compound,n}\|null}]` |
| `locations.json` | data-engineer (+fields) | spacy+nltk | `[{location,postings,top_skills}]` |
| `titles.json` | data-engineer (+fields) | spacy+nltk | `[{title,postings,top_skills}]` |
| `sentiment.json` | nltk-expert | nltk | Glassdoor reviews: `{overall:{mean_compound,pos_share,neg_share,n}, by_rating:[{rating,mean_compound,n}], by_company:[{company,mean_compound,n}]}` |
| `samples.json` | spacy-expert | spacy | `[{job_id,title,company,text,ents:[{start,end,label}]}]`: about 20 excerpts of at most 1,500 characters, in displaCy `manual=True` format, labels ORG/GPE/LOC/SKILL |
| `eval.json` | qa-evaluator | n/a | metrics for the report |

Rules:
- UTF-8 with `ensure_ascii=False`.
- Numbers rounded to 4 decimals.
- Lists sorted by descending count, with a stable key order.

Changing a schema requires orchestrator approval.

The browser feature "Find Skills for Job Posting" reads only `skill_vocab.json`. It computes everything else live from the pasted text.
