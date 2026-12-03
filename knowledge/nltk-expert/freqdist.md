# FreqDist and ConditionalFreqDist

Sources:
- https://www.nltk.org/api/nltk.probability.FreqDist.html
- https://www.nltk.org/book/ch02.html (Conditional Frequency Distributions)

## FreqDist (subclass of `collections.Counter`)
> "A frequency distribution records the number of times each outcome of an experiment has occurred. For example, a frequency distribution could be used to record the frequency of each word type in a document."

```python
>>> from nltk.tokenize import word_tokenize
>>> from nltk.probability import FreqDist
>>> fdist = FreqDist(word.lower() for word in word_tokenize(sent))
```

| Method | Meaning (from the API page) |
|--------|-----------------------------|
| `N()` | Total number of sample outcomes recorded (tokens) |
| `B()` | Number of bins (distinct samples) with count > 0. Same as `len(fd)` |
| `freq(sample)` | count / N, a float in [0, 1] |
| `most_common(n)` | The n most common samples with counts, from most to least common |
| `hapaxes()` | Samples that occur exactly once |
| `max()` | Sample with the most outcomes (ties are undefined) |
| `r_Nr()` | Maps r to Nr, the number of samples with frequency r |
| `tabulate()` / `plot()` | Text table / matplotlib plot (`plot` needs matplotlib; not used in the build) |
| `update()` | Like Counter.update, and also invalidates the cached N |

## ConditionalFreqDist
From the NLTK Book chapter 2:

```python
>>> cfd = nltk.ConditionalFreqDist(
...           (genre, word)
...           for genre in brown.categories()
...           for word in brown.words(categories=genre))
>>> cfd.tabulate(conditions=genres, samples=modals)
```

Use it in this project for **top words per company** (`(company_name, word)`), **per location** and **per job title**. `cfd[cond].most_common(10)` gives each group's top words.

## Project rules
- Document frequency (how many postings mention a word or skill) = build a `FreqDist` over `set(tokens)` per posting. This is the main metric for skills ("asked for in 23% of postings"). Report it next to raw counts.
- Serialize as `[{"term": t, "count": c}]`, not as a Python dict repr.
