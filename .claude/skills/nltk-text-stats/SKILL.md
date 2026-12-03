---
name: nltk-text-stats
description: "Tokenize review text and compute word frequencies, document frequencies and bigram/trigram collocations with NLTK (RegexpTokenizer, stopwords, FreqDist, ConditionalFreqDist, BigramCollocationFinder with LLR and PMI). Use for top-words and top-phrases outputs."
---
# NLTK Text Statistics

Read first: `../../../knowledge/nltk-expert/tokenizers.md`, `freqdist.md`, `collocations.md`, `stopwords.md`.

## Recipe
```python
from nltk.tokenize import RegexpTokenizer
from nltk.corpus import stopwords
from nltk import FreqDist
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.metrics import BigramAssocMeasures as B

TOK = RegexpTokenizer(r"[A-Za-z][A-Za-z+#.\-']*")
STOP = set(stopwords.words("english")) | DOMAIN_STOP   # pipeline/domain_stopwords.txt
def tokens(text): return [t.lower().strip(".'") for t in TOK.tokenize(text)]
docs = [[t for t in tokens(r) if t not in STOP and len(t) > 1] for r in reviews]
fd  = FreqDist(t for d in docs for t in d)          # term counts
dfq = FreqDist(t for d in docs for t in set(d))     # document frequency
bf = BigramCollocationFinder.from_documents(docs)   # never spans two reviews
bf.apply_freq_filter(10)
top = bf.score_ngrams(B.likelihood_ratio)[:100]     # default ranking; PMI as secondary
```
## Rules
- Run **separately for `pros` and `cons`**: the contrast is the story.
- Keep negators ("not", "no", "never") out of the stopword list for VADER, but in it for counting.
- Always `apply_freq_filter` before PMI. Report `freq`, `llr`, `pmi` per phrase (see json-data-contract).
- Domain stopwords for reviews: "company", "work", "working", "job", "people", "lot", "get", "good"? (review "good" by hand, it is sentiment-bearing).
