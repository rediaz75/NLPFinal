---
name: data-visualization
description: "Choose and build clear Chart.js charts and tables for word counts, phrases, sentiment and group comparisons. Use when designing or reviewing any chart in the app or report."
---
# Data Visualization

Read first: `../../../knowledge/frontend-viz/chartjs.md`, `accessibility.md`.

- Rankings (top words/phrases/firms): **horizontal bar**, sorted, ≤ 20 bars, labels on the axis.
- Pros vs. cons: two side-by-side bar charts with the same x-scale, not one stacked chart.
- Sentiment by star rating: vertical bar, x = 1–5 stars, y = mean compound with a zero line; diverging colors (negative/positive) plus text labels.
- Groups with < 30 reviews: hide or grey out and say why.
- Always show `n` (number of reviews) in titles or tooltips.
- No pie charts for > 3 categories; no 3D; no dual axes.
- Every chart gets a data-table twin (see web-accessibility).
