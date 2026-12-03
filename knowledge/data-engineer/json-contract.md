# JSON Data Contract (Build → Front End and Pyodide)

Sources: project design docs [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md) §4.3.3, [postings-dataset.md](postings-dataset.md), [reviews-dataset.md](reviews-dataset.md).
Version: **schema_version 2** (approved by the orchestrator on 2026-12-03). The schemas in `pipeline/schemas/<file>.schema.json` (JSON Schema draft 2020-12) are the source of truth; this table summarizes them. The build validates each file before writing it, and QA validates every file again in `tests/test_schemas.py`.

Every file is a JSON **object** with a `"library"` field: `"nltk"`, `"spacy"`, `"spacy+nltk"` or `"none"` (no NLP library, e.g. metadata). The front end uses it for the badge on each panel. List data sits under a named key next to `library` and `n_postings`.

| File | Producer | `library` | Shape (besides `library`) |
|------|----------|-----------|---------------------------|
| `meta.json` | data-engineer | none | `{schema_version, app, datasets:[{name,role,url,mirror_url,license,license_url,attribution,rows_used,fallback}], derived_data_license, seed, samples, counts, built_at, versions:{python,nltk,spacy,model,pyodide}, timings, skill_vocab_size}` |
| `top_words.json` | nltk-expert | nltk | `{n_postings,total_tokens, all:[{term,count,doc_freq}]}` top 200 |
| `collocations.json` | nltk-expert | nltk | `{n_postings,min_freq, ranking:{bigrams:"llr",trigrams:"freq"}, ranking_note, bigrams:[{phrase,freq,llr,pmi}], trigrams:[...], bigrams_by_pmi:[...], trigrams_by_pmi:[...], bigrams_candidates, trigrams_candidates}` |
| `skills_nltk.json` | nltk-expert | nltk | `{method,n_postings, skills:[{skill,postings,share}]}`: frequency-based view (`MWETokenizer`) over the full NLTK sample |
| `skills.json` | spacy-expert (+nltk counts) | spacy+nltk | `{method,n_postings, skills:[{skill,postings,share}]}`: syntax-based view (`SKILL` EntityRuler), postings counted with `FreqDist` |
| `skills_in_context.json` | spacy-expert | spacy | `{method,n_postings, skills:[{skill,count,required,preferred,in_vocab,example}]}` |
| `skill_vocab.json` | data-engineer | none | `{size, skills:[...]}`: the flat list for the browser |
| `noun_chunks.json` | spacy-expert | spacy+nltk | `{method,n_postings, chunks:[{phrase,count,postings}]}` top 200 |
| `entities.json` | spacy-expert | spacy | `{n_postings, ORG:[{text,count}], GPE:[...], LOC:[...], org_matches_company_rate, org_matches_company_n, job_title_match_rate, note}` (no PERSON) |
| `companies.json` | data-engineer | nltk | `{n_postings,method, companies:[{company,postings,top_skills,review_sentiment:{mean_compound,n}\|null}]}` |
| `locations.json` | data-engineer | nltk | `{n_postings,min_postings,other_postings, locations:[{location,postings,top_skills}]}` |
| `titles.json` | data-engineer | nltk | `{n_postings,min_postings,other_postings, titles:[{title,postings,top_skills}]}` |
| `sentiment.json` | nltk-expert | nltk | Glassdoor reviews: `{method, overall:{mean_compound,pos_share,neg_share,n}, by_field:{headline,pros,cons}, by_rating:[{rating,mean_compound,n}], by_company:[{company,mean_compound,pos_share,neg_share,n}], min_reviews, join:{...}}` |
| `samples.json` | spacy-expert | spacy | `{format, samples:[{job_id,title,company,text,ents:[{start,end,label}]}]}`: about 20 excerpts ≤ 1,500 characters, displaCy `manual=True` format, labels ORG/GPE/LOC/SKILL, PERSON names masked as `[name]` |
| `eval.json` | qa-evaluator | none | `{labels_note, seed, sample, skills, ner, vader, collocations}`: metrics for the report; `labels_note` must say the gold labels are agent-labeled |

`companies`, `locations` and `titles` are `nltk` because their groups come from the structured columns and their `top_skills` from NLTK skill matching (and VADER for sentiment). Rare locations and titles are not listed; their total is in `other_postings`.

Rules:
- UTF-8 with `ensure_ascii=False`.
- Numbers rounded to 4 decimals.
- Lists sorted by descending count, with a stable key order.
- Each file < 1 MB (the build fails otherwise).

Changing a schema requires orchestrator approval and a `schema_version` bump.

The browser feature "Find Skills for Job Posting" reads only `skill_vocab.json` (plus `skills_nltk.json` for "skills this posting doesn't mention"). It computes everything else live from the pasted text.
