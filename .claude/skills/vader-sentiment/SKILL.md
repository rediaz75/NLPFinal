---
name: vader-sentiment
description: "Score sentiment with NLTK VADER (SentimentIntensityAnalyzer.polarity_scores), choose thresholds, aggregate by company/rating, and explain results. Use for sentiment.json, per-company sentiment, and the live review analyzer."
---
# VADER Sentiment

Read first: `../../../knowledge/nltk-expert/vader.md`.

```python
from nltk.sentiment import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()      # needs vader_lexicon
s = sia.polarity_scores(text)           # {'neg','neu','pos','compound'}
label = "positive" if s["compound"] >= 0.05 else "negative" if s["compound"] <= -0.05 else "neutral"
```
- Feed **raw text** (case, punctuation, "!!!", emoji matter). Do not lowercase or remove stopwords first.
- Score `headline`, `pros`, `cons` separately and the joined review. Expected: mean(pros) > 0 > mean(cons).
- Aggregate: mean compound and share pos/neg per firm (min 30 reviews), per `overall_rating`.
- Evaluation: Pearson/Spearman between review compound and `overall_rating` (see nlp-evaluation skill).
- Known limits to state in the UI: sarcasm, domain words ("cheap" management vs. cheap lunch), "cons" written neutrally.
- Round to 4 decimals. Cite Hutto & Gilbert (2014).
