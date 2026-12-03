---
name: data-visualization
description: "Choose and build clear Chart.js charts and tables for word counts, phrases, sentiment and group comparisons. Use when designing or reviewing any chart in the app or report."
---
# Data Visualization

Read first: `../../../knowledge/frontend-viz/chartjs.md`, `accessibility.md`.

- Rankings (top words/phrases/firms): **horizontal bar**, sorted, ≤ 20 bars, labels on the axis.
- Top skills: horizontal bar of share of postings (%), with the count in the tooltip.
- NLTK vs. spaCy skill views: two side-by-side bar charts with the same x-scale ("frequency-based" vs. "syntax-based").
- Employer sentiment (reviews): horizontal bar per company with a zero line; diverging colors plus text labels; per-star-rating bar for the evaluation.
- Groups with < 20 postings (or < 30 reviews for sentiment): hide or grey out and say why.
- Always show `n` (postings or reviews) in titles or tooltips.
- No pie charts for > 3 categories; no 3D; no dual axes.
- Every chart gets a data-table twin (see web-accessibility).
