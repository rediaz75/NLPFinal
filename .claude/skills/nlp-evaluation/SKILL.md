---
name: nlp-evaluation
description: "Evaluate NLP quality: skill-extraction precision/recall on hand-labeled postings (spaCy SKILL vs. NLTK MWETokenizer vs. dependency patterns), spaCy NER precision and ORG-vs-company agreement, VADER vs. review star ratings, PMI vs. LLR collocation ranking. Use when producing eval.json or report numbers."
---
# NLP Evaluation

Read first: `../../../knowledge/qa-evaluator/nlp-evaluation.md`.

- Skills: 30 hand-labeled postings (`tests/fixtures/skills_gold.jsonl`); precision/recall/F1 per extractor.
- VADER (reviews): Pearson + Spearman (compound vs. `overall_rating`); mean compound per star; 3-class (≤2 / 3 / ≥4 vs. ±0.05) accuracy and macro-F1 with a confusion matrix.
- NER: 50 hand-labeled posting excerpts (`tests/fixtures/ner_gold.jsonl`), plus ORG ↔ `company_name` agreement, precision/recall per label; list top error types.
- Collocations: `nltk.metrics.spearman.spearman_correlation` between PMI and LLR rankings; precision@20 by human judgment.
- Report `n` and the sample seed with every number. Write to `site/data/eval.json`.
- Use scipy only in the build/eval scripts, never in `nlp_core`.
