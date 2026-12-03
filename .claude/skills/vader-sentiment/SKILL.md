---
name: vader-sentiment
description: "Score employer sentiment with NLTK VADER (SentimentIntensityAnalyzer.polarity_scores) on the secondary Glassdoor reviews dataset, aggregate by company and star rating, and evaluate against ratings. Use for sentiment.json and the review_sentiment field of companies.json."
---
# VADER Sentiment

Read first: `../../../knowledge/nltk-expert/vader.md`.

```python
from nltk.sentiment import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()      # needs vader_lexicon
s = sia.polarity_scores(text)           # {'neg','neu','pos','compound'}
label = "positive" if s["compound"] >= 0.05 else "negative" if s["compound"] <= -0.05 else "neutral"
```
- VADER runs on **Glassdoor reviews only**, at build time. Not on job postings (uniformly upbeat, docs/01-nltk.md §1.5) and not in the browser.
- Feed **raw text** (case, punctuation, "!!!", emoji matter). Do not lowercase or remove stopwords first.
- Score `headline`, `pros`, `cons` separately and the joined review. Expected: mean(pros) > 0 > mean(cons).
- Join to postings on a normalized company name. Aggregate mean compound and pos/neg share per matched company (min 30 reviews) and per `overall_rating`. Report join coverage.
- Evaluation: Pearson/Spearman between review compound and `overall_rating` (see nlp-evaluation skill).
- Known limits to state in the UI: sarcasm, domain words, "cons" written neutrally, UK-heavy reviews vs. US-heavy postings.
- Round to 4 decimals. Cite Hutto & Gilbert (2014).
