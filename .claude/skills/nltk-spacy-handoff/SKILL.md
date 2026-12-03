---
name: nltk-spacy-handoff
description: "Define how spaCy output (lemmas, cleaned noun chunks) feeds NLTK counting and collocation tools, and which library owns which step. Use when combining both libraries or deciding where a feature belongs."
---
# NLTK ↔ spaCy Hand-off

Read first: `../../../knowledge/nltk-expert/freqdist.md`, `../../../knowledge/spacy-expert/noun-chunks-lemmas-deps.md`.

| Step | Owner | Why |
|------|-------|-----|
| Clean text | shared `nlp_core.clean` | parity |
| Fast token counts, collocations, VADER | NLTK | statistical, also runs in browser |
| Entities, noun chunks, lemmas, dependency aspects | spaCy | needs a trained parser |
| Counting spaCy phrases | NLTK `FreqDist` | one counting API everywhere |

```python
from nltk import FreqDist
chunk_fd = FreqDist(" ".join(t.lemma_.lower() for t in c if t.pos_ not in {"DET","PRON"}) for doc in docs for c in doc.noun_chunks)
lemma_docs = [[t.lemma_.lower() for t in doc if t.is_alpha and not t.is_stop] for doc in docs]
BigramCollocationFinder.from_documents(lemma_docs)   # lemma collocations: "good benefit" == "good benefits"
```
- Report both views side by side: "NLTK surface bigrams" vs. "spaCy noun phrases". Disagreements are a finding for the report.
