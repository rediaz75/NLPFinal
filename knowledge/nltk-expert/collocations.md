# Collocations

Source: NLTK HOWTO "Sample usage for collocations", https://www.nltk.org/howto/collocations.html

> "Collocations are expressions of multiple words which commonly co-occur."

## Finders
```python
>>> from nltk.collocations import *
>>> bigram_measures = nltk.collocations.BigramAssocMeasures()
>>> trigram_measures = nltk.collocations.TrigramAssocMeasures()
>>> finder = BigramCollocationFinder.from_words(tokens)
>>> finder.nbest(bigram_measures.pmi, 10)
```
- `BigramCollocationFinder`, `TrigramCollocationFinder` and `QuadgramCollocationFinder` "by default consider all ngrams in a text as candidate collocations".
- They can also be built from FreqDists: `BigramCollocationFinder(word_fd, bigram_fd)`.
- `window_size=N` allows the words to be up to N apart ("spanning intervening words").
- `finder.score_ngrams(measure)` returns all scored n-grams. `finder.nbest(measure, n)` returns the top n. `finder.above_score(measure, min)` returns those above a threshold.
- `finder.ngram_fd` holds the raw n-gram frequencies.
- Project note: `BigramCollocationFinder.from_documents(list_of_token_lists)` keeps bigrams from crossing posting boundaries.
- As built: each "document" is a **segment**: a posting split at bullets and sentence ends (`nlp_core.segments`). So n-grams never cross postings, bullets or sentences, in the build and in the browser.
- As built: **trigrams are ranked by frequency**, not LLR. NLTK's trigram likelihood ratio is dominated by any strong pair inside the trigram. LLR and PMI are still reported. Bigrams stay ranked by LLR.
- Measured result (eval.json): PMI vs. LLR Spearman on the top-100 bigrams is −0.07, so the two rankings disagree. Precision@20 for LLR is 0.40 (agent-judged).

## Filtering candidates (essential)
> "While these words are highly collocated, the expressions are also very infrequent. Therefore it is useful to apply filters, such as ignoring all bigrams which occur less than three times in the corpus."

```python
finder.apply_freq_filter(3)                       # drop rare n-grams
finder.apply_word_filter(lambda w: len(w) < 3 or w.lower() in ignored_words)  # stopwords
finder.apply_ngram_filter(lambda w1, w2, w3: 'and' in (w1, w3))               # whole-ngram filter
```
> "it is often important to remove low frequency candidates, as we lack sufficient evidence about their significance as collocations"

## Association measures
Measure functions take the marginals of a contingency table (bigram case: `n_ii, (n_ix, n_xi), n_xx`).

| Measure | Call | Notes |
|---------|------|-------|
| Raw frequency | `bigram_measures.raw_freq` | Plain frequency ranking |
| Pointwise Mutual Information | `bigram_measures.pmi` | Favors rare pairs, so always apply a frequency filter first |
| Likelihood ratio (Dunning 1993) | `bigram_measures.likelihood_ratio` | Robust ranking. **Project default.** |
| Student's t | `bigram_measures.student_t` | Manning & Schütze 5.3.2 |
| Chi-square | `bigram_measures.chi_sq` | Manning & Schütze 5.3.3 |

## Comparing rankings
The HOWTO shows Spearman correlation between rankings from different measures:
```python
from nltk.metrics.spearman import spearman_correlation, ranks_from_sequence
spearman_correlation(ranks_from_sequence(list_a), ranks_from_sequence(list_b))  # -1.0 .. 1.0
```
This is useful for the evaluation report (PMI vs. LLR agreement).

## Keyword analysis
The HOWTO also uses `likelihood_ratio` to find words that are characteristic of one sub-corpus versus the whole. In this project, use it for words characteristic of one job-title family (for example titles containing "data" or "nurse") versus all postings.
