# NLP Evaluation Plan

Sources:
- VADER API and citation: https://www.nltk.org/api/nltk.sentiment.vader.html
- Spearman rank correlation helpers: https://www.nltk.org/howto/collocations.html (Ranking and correlation)
- Model accuracy card: https://spacy.io/models/en#en_core_web_sm
- Datasets: knowledge/data-engineer/postings-dataset.md, reviews-dataset.md

## 1. Skill extraction (headline metric, postings)
- Hand-label the skills in 30 sampled postings (`tests/fixtures/skills_gold.jsonl`).
- Report precision, recall and F1 for:
  - the spaCy `SKILL` EntityRuler/PhraseMatcher;
  - the NLTK `MWETokenizer` browser matcher;
  - the dependency "experience with X" extractor.
- Expected trade-off: dictionary matching gives high precision but misses new skills; the dependency patterns find unlisted skills.
- Where `skills_desc` is filled in, compare it with the extracted skills as a weak second check.
- Browser vs. build: the same postings through `nlp_core.analyze` should give the same skills as the build.

## 2. spaCy NER (postings)
- The published scores for `en_core_web_sm` are ENTS_P/R/F = 0.84/0.84/0.84 (OntoNotes, news/web text). Posting text is different, so measure it.
- Hand-label 50 posting excerpts for ORG/GPE/LOC. Compute precision and recall per label.
- Record the known failure types: tools tagged ORG, lowercase names.
- Report the `ORG` ↔ `company_name` agreement rate.

## 3. VADER vs. star ratings (reviews, secondary)
- Ground truth: `overall_rating` (1–5) in the Glassdoor reviews.
- Report the Pearson and Spearman correlation between review-level `compound` and `overall_rating`, plus mean compound per star level.
- 3-class check: rating ≤2 = negative, 3 = neutral, ≥4 = positive, vs. VADER labels at ±0.05. Report accuracy and macro-F1.
- Sanity check: mean compound of `pros` > 0 > mean compound of `cons`.
- Report how many posting companies matched reviews (join coverage).

## 4. Collocations (postings)
- Spearman correlation between the PMI and LLR rankings of the top-100 bigrams (`nltk.metrics.spearman.spearman_correlation`).
- Precision@20: the fraction of the top 20 LLR bigrams that are real skills or meaningful phrases, judged by a human.

## Output
- Write `site/data/eval.json`.
- Write a markdown table for the report (docs-writer uses it).
- Report `n` and the seed with every number.
