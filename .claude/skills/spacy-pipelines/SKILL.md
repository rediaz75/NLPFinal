---
name: spacy-pipelines
description: "Load and run spaCy en_core_web_sm efficiently (nlp.pipe, select_pipes, batch_size), and extract entities, noun chunks, lemmas, dependency patterns, EntityRuler/PhraseMatcher matches and displaCy JSON. Use for any spaCy code in the build."
---
# spaCy Pipelines

Read first: every file in `../../../knowledge/spacy-expert/`.

```python
import spacy
nlp = spacy.load("en_core_web_sm")          # 3.8.0, pinned wheel in requirements.txt
for doc in nlp.pipe(texts, batch_size=256): # never nlp() in a loop
    ents   = [(e.text, e.label_) for e in doc.ents if e.label_ in {"ORG","GPE","LOC"}]
    chunks = [c for c in doc.noun_chunks]
```
- Disable what a pass does not need: `with nlp.select_pipes(disable=["ner"]):` for chunks only.
- Truncate each review to 2,000 chars. Process a 5,000-review sub-sample (time budget: see build-performance).
- Clean noun chunks: drop leading DET/PRON, lemmatize, lowercase; drop chunks that are only pronouns ("they", "you").
- Aspects: `amod` (adj → noun: "good benefits") and `acomp` with `nsubj` ("management is poor").
- EntityRuler `before="ner"` for custom `TOPIC` labels (patterns in `pipeline/patterns/topics.jsonl`).
- Output displaCy manual format (`{text, ents:[{start,end,label}]}`) for samples.json; character offsets.
- **Never** import spaCy in `site/` code. It cannot run in Pyodide.
