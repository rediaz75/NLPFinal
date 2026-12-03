---
name: spacy-pipelines
description: "Load and run spaCy en_core_web_sm efficiently over job-posting descriptions (nlp.pipe, select_pipes, batch_size), and extract entities, SKILL matches (EntityRuler/PhraseMatcher), noun chunks, lemmas, experience-with-X dependency patterns and displaCy JSON. Use for any spaCy code in the build."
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
- Truncate each description to 5,000 chars. Start with a 2,000-posting sub-sample; raise only if build timings allow (see build-performance).
- EntityRuler `before="ner"` with `SKILL` **token patterns** built from `pipeline/patterns/skills.txt` (`LOWER` per token, `ORTH` for `R`/`C`; phrase patterns trigger warning W012 and are slow), so "Python"/"AWS" become SKILL, not ORG. `JOB_TITLE` rules go in a second EntityRuler **after** `ner`. No company ORG patterns (keeps the ORG-vs-company metric honest).
- Clean noun chunks: drop leading DET/PRON and filler adjectives ("strong", "excellent", "proven"), lemmatize, lowercase.
- Skills in context: {experience, proficiency, knowledge, familiarity, expertise} → `prep` (with/in/of) → `pobj` + `conjuncts`; tag required vs. preferred by sentence cues.
- Filter `ORG` entities against the skill vocabulary; never output `PERSON`.
- Output displaCy manual format (`{text, ents:[{start,end,label}]}`) for samples.json; character offsets.
- **Never** import spaCy in `site/` code. It cannot run in Pyodide.
