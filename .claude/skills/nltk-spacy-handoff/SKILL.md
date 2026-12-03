---
name: nltk-spacy-handoff
description: "Define how spaCy output (lemmas, cleaned noun chunks) feeds NLTK counting and collocation tools, and which library owns which step. Use when combining both libraries or deciding where a feature belongs."
---
# NLTK ↔ spaCy Hand-off

Read first: `../../../knowledge/nltk-expert/freqdist.md`, `../../../knowledge/spacy-expert/noun-chunks-lemmas-deps.md`.

| Step | Owner | Why |
|------|-------|-----|
| Clean text | shared `nlp_core.clean` | parity |
| Fast token counts, collocations, browser skill matching | NLTK | statistical, also runs in browser |
| VADER on reviews (secondary data) | NLTK | lexicon-based sentiment |
| Entities, SKILL EntityRuler, noun chunks, lemmas, "experience with X" | spaCy | needs a trained parser |
| Counting spaCy phrases | NLTK `FreqDist` | one counting API everywhere |

```python
from nltk import FreqDist
skill_df = FreqDist(s for doc in docs for s in {e.text.lower() for e in doc.ents if e.label_ == "SKILL"})  # postings per skill
chunk_fd = FreqDist(" ".join(t.lemma_.lower() for t in c if t.pos_ not in {"DET","PRON"}) for doc in docs for c in doc.noun_chunks)
lemma_docs = [[t.lemma_.lower() for t in doc if t.is_alpha and not t.is_stop] for doc in docs]
BigramCollocationFinder.from_documents(lemma_docs)   # lemma collocations: "relational database" == "relational databases"
```
- Report both views side by side: "frequency-based (NLTK)" vs. "syntax-based (spaCy)" skills. Disagreements are a finding for the report.
- The skill vocabulary is shared: spaCy patterns at build time, NLTK MWETokenizer in the browser.
