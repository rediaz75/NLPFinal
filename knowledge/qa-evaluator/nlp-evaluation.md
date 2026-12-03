# NLP Evaluation Plan

Sources:
- VADER API and citation: https://www.nltk.org/api/nltk.sentiment.vader.html
- Spearman rank correlation helpers: https://www.nltk.org/howto/collocations.html (Ranking and correlation)
- Model accuracy card: https://spacy.io/models/en#en_core_web_sm
- Review schema: knowledge/data-engineer/review-dataset.md

## 1. VADER vs. star ratings (headline metric)
- Ground truth: `overall_rating` (1–5).
- Report the Pearson and Spearman correlation between review-level `compound` (`headline+pros+cons`) and `overall_rating`, plus mean compound per star level.
- 3-class check: rating ≤2 = negative, 3 = neutral, ≥4 = positive, vs. VADER labels at ±0.05. Report accuracy and macro-F1. Expect weak neutral performance.
- Sanity check: mean compound of `pros` > 0 > mean compound of `cons`.

## 2. spaCy NER
- The published scores for `en_core_web_sm` are ENTS_P/R/F = 0.84/0.84/0.84 (on OntoNotes, news/web text). Our review text is informal, so measure it.
- Hand-label 50 sampled reviews for ORG/GPE/LOC. Compute precision and recall. Record known failure types (lowercase firm names, products tagged ORG).
- ORG ↔ `firm` agreement rate (from companies.json).

## 3. Collocations
- Spearman correlation between the PMI and LLR rankings of the top-100 bigrams (`nltk.metrics.spearman.spearman_correlation`).
- Manual precision@20: the fraction of the top 20 LLR bigrams that a human judges to be meaningful phrases.

## Output
Write `site/data/eval.json` and a markdown table for the report (docs-writer uses it).
