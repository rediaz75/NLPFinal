---
name: nlp-evaluation
description: "Evaluate NLP quality: VADER vs. star ratings (correlation, 3-class accuracy/F1), spaCy NER precision on hand-labeled reviews, PMI vs. LLR collocation ranking. Use when producing eval.json or report numbers."
---
# NLP Evaluation

Read first: `../../../knowledge/qa-evaluator/nlp-evaluation.md`.

- VADER: Pearson + Spearman (compound vs. `overall_rating`); mean compound per star; 3-class (≤2 / 3 / ≥4 vs. ±0.05) accuracy and macro-F1 with a confusion matrix.
- NER: 50 hand-labeled reviews (`tests/fixtures/ner_gold.jsonl`), precision/recall per label; list top error types.
- Collocations: `nltk.metrics.spearman.spearman_correlation` between PMI and LLR rankings; precision@20 by human judgment.
- Report `n` and the sample seed with every number. Write to `site/data/eval.json`.
- Use scipy only in the build/eval scripts, never in `nlp_core`.
