---
name: nltk-text-stats
description: "Tokenize job-posting text and compute word frequencies, document frequencies and bigram/trigram collocations with NLTK (RegexpTokenizer, stopwords, FreqDist, ConditionalFreqDist, BigramCollocationFinder with LLR and PMI). Use for top-words, top-phrases and skill-count outputs, and for browser skill matching with MWETokenizer."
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
def tokens(text): return [t.lower().rstrip(".'") for t in TOK.tokenize(text)]  # rstrip keeps .net whole
docs = [[t for t in tokens(d) if t not in STOP and len(t) > 1] for d in descriptions]
fd  = FreqDist(t for d in docs for t in d)          # term counts
dfq = FreqDist(t for d in docs for t in set(d))     # document frequency
bf = BigramCollocationFinder.from_documents(docs)   # never spans two postings
bf.apply_freq_filter(10)
top = bf.score_ngrams(B.likelihood_ratio)[:100]     # default ranking; PMI as secondary
```
## Rules
- Document frequency (share of postings that mention a word or skill) is the headline metric; raw counts are secondary.
- N-grams never cross postings, bullets or sentences: run the finders over `nlp_core.segments(...)`.
- Rank bigrams by LLR; rank **trigrams by frequency** (NLTK's trigram LLR is dominated by a strong inner pair). Still report LLR and PMI.
- Always `apply_freq_filter` before PMI. Report `freq`, `llr`, `pmi` per phrase (see json-data-contract).
- Domain stopwords for postings (docs/01-nltk.md §1.2): "experience", "work", "team", "job", "role", "opportunity", "company", "including", "ability", "strong", "years", "required", "preferred", "position", "candidate", "equal", "employer", "benefits", "status". Boilerplate trigrams ("equal opportunity employer") get filtered.

## Skill matching (browser, "Find Skills for Job Posting")
```python
from nltk.tokenize import MWETokenizer
mwe = MWETokenizer([tuple(s.split()) for s in vocab if " " in s], separator=" ")
toks = mwe.tokenize(tokens(text))
hits = FreqDist(t for t in toks if t in VOCAB)          # VOCAB = set(skill_vocab.json["skills"])
```
`nlp_core.analyze(text, vocab)` returns `{skills, top_words, bigrams, trigrams, word_count}`. No VADER, no NLTK data beyond stopwords.
