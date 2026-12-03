# 1. NLTK: What It Does Best for the Skills Finder

NLTK (Natural Language Toolkit) is strongest at **classic statistical text processing over token streams**. In our app it owns everything that is *counting*: which words and multi-word phrases show up most often, and which word pairs occur together more often than chance would predict. It also gives us the **VADER** sentiment analyzer, which spaCy does not include.

## 1.1 Tokenizing

| Tool | Use in our app |
|------|----------------|
| `nltk.sent_tokenize(text)` | Splits a job description into sentences. It uses the Punkt model, so the `punkt_tab` data must be downloaded. |
| `nltk.word_tokenize(text)` | Treebank-style word tokens, used as input to `FreqDist` and the collocation finders. |
| `nltk.tokenize.RegexpTokenizer(r"[A-Za-z][A-Za-z+#.\-]*")` | A custom tokenizer that keeps tech tokens such as `C++`, `C#`, `.NET` and `Node.js` in one piece. **Recommended for skill counting**, because `word_tokenize` splits `C++` into `C`, `+`, `+`. |
| `nltk.tokenize.MWETokenizer` | Merges known multi-word skills into a single token, so "machine learning" becomes `machine_learning`. |

**Gotcha:** Job descriptions often contain HTML remnants, bullet characters (•, ·), URLs and emails. Strip those *before* tokenizing.

## 1.2 Stopwords

```python
from nltk.corpus import stopwords
STOP = set(stopwords.words("english"))
```

- The stock list has about 180 English function words. That is not enough for job postings. **Add a domain stoplist** with words that appear in almost every posting but are not skills, such as "experience", "work", "team", "job", "role", "opportunity", "company", "including", "ability", "strong", "years", "required", "preferred", "position", "candidate", "equal", "employer", "benefits" and "status".
- Build the domain list from the data. Take the top `FreqDist` words that appear in more than about 50% of documents, then review them by hand.
- Apply stopword filtering **after lowercasing** and **before** counting frequencies and collocations. Pass it to the collocation finder as a word filter, as shown below.

## 1.3 Frequency (FreqDist)

```python
from nltk import FreqDist
fd = FreqDist(tok.lower() for tok in tokens if tok.lower() not in STOP and len(tok) > 1)
fd.most_common(50)
```

- `FreqDist` is the backbone of the "most common skill words" chart.
- Use `ConditionalFreqDist` to count **per group**, such as top skills per job title or per location: `ConditionalFreqDist((title, w) for title, words in ... for w in words)`.
- For "how many postings mention X" (document frequency), count the **set** of tokens per document instead of raw tokens. This is usually the more meaningful metric for skills.

## 1.4 Collocations (bigrams and trigrams)

This is NLTK's standout feature for our use case. Multi-word skills such as "machine learning", "project management", "customer service", "data analysis" and "power bi" come out of collocation scoring.

```python
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.metrics import BigramAssocMeasures, TrigramAssocMeasures

bf = BigramCollocationFinder.from_words(tokens)          # or from_documents(list_of_token_lists)
bf.apply_freq_filter(20)                                 # ignore rare pairs (tune to corpus size)
bf.apply_word_filter(lambda w: w in STOP or len(w) < 2)
top_pmi  = bf.nbest(BigramAssocMeasures.pmi, 50)              # strongly associated, can favor rare pairs
top_llr  = bf.nbest(BigramAssocMeasures.likelihood_ratio, 50) # robust ranking, recommended default
top_freq = bf.score_ngrams(BigramAssocMeasures.raw_freq)[:50]
```

- **Use `from_documents`** so that bigrams never span two different postings.
- **Always apply a frequency filter** before PMI. Raw PMI ranks pairs that occur only once at the top.
- **Likelihood ratio** (`likelihood_ratio`) is the most reliable single ranking for "real phrases". Show PMI as a secondary view.
- Trigrams such as "equal opportunity employer" are mostly boilerplate. Add them to the domain stoplist or filter them out.

## 1.5 VADER Sentiment

```python
from nltk.sentiment import SentimentIntensityAnalyzer
sia = SentimentIntensityAnalyzer()            # needs nltk.download("vader_lexicon")
sia.polarity_scores("Great culture, but long hours.")
# -> {'neg': ..., 'neu': ..., 'pos': ..., 'compound': ...}
```

- VADER is a lexicon- and rule-based scorer. It needs no training, is fast, and handles negation ("not good"), intensifiers ("very") and punctuation and capitals ("GREAT!!!").
- `compound` is in the range [-1, 1]. Common cutoffs are **≥ 0.05 positive** and **≤ -0.05 negative**.
- **Where it fits in our app:** Job descriptions are written to sound positive, so VADER on them says little. It works much better on **employee reviews** (Glassdoor `pros`/`cons`/`headline`, see [03-dataset.md](03-dataset.md)). Use it to show average sentiment per company, joined on company name.
- Sanity check: `overall_rating` (1–5 stars) in the review data gives us ground truth to correlate against VADER `compound`. That correlation is a nice evaluation result for the report.

## 1.6 Other NLTK Pieces Worth Knowing

- `nltk.stem.WordNetLemmatizer` and `PorterStemmer` are available, but **prefer spaCy lemmas** (see [02-spacy.md](02-spacy.md)). They take part-of-speech into account and reuse the parse we already run.
- `nltk.Text(tokens).concordance("python")` is a quick keyword-in-context view, useful for a "show me examples" panel.
- `nltk.ngrams(tokens, n)` gives plain n-grams when you need counts without association scoring.

## 1.7 Required NLTK Data Packages

From <https://www.nltk.org/data.html>: download data with the downloader. With `-d`, it goes to a custom directory, and you must then point the `NLTK_DATA` environment variable at it.

```bash
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords vader_lexicon wordnet
export NLTK_DATA=./nltk_data
```

| Package | Needed for |
|---------|-----------|
| `punkt_tab` | `sent_tokenize` and `word_tokenize`. NLTK 3.9+ uses `punkt_tab`; older code calls this `punkt`. |
| `stopwords` | The stopword list |
| `vader_lexicon` | `SentimentIntensityAnalyzer` |
| `wordnet` | Only if using `WordNetLemmatizer` (optional) |

**Version note:** Pyodide stable (314.0.8) ships **nltk 3.9.4**, so the same NLTK code can also run in the browser. See [04-netlify-deployment.md](04-netlify-deployment.md).

## 1.8 Summary: NLTK's Job in the Pipeline

```
raw description ─► clean ─► RegexpTokenizer ─► lowercase ─► stopword filter (stock + domain)
                                    │
                                    ├─► FreqDist / ConditionalFreqDist   → "Top skill words" chart
                                    ├─► Bigram/Trigram CollocationFinder → "Top skill phrases" chart
                                    └─► (reviews) VADER polarity_scores  → "Company sentiment" panel
```

## Sources

- NLTK data installation: https://www.nltk.org/data.html
- NLTK collocations HOWTO: https://www.nltk.org/howto/collocations.html
- NLTK sentiment (VADER) API: https://www.nltk.org/api/nltk.sentiment.vader.html
- Hutto & Gilbert (2014), "VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text", ICWSM.
- Pyodide package list (nltk 3.9.4): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
