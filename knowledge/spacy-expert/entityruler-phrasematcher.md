# EntityRuler and PhraseMatcher

Source: https://spacy.io/usage/rule-based-matching

## PhraseMatcher: large term lists
> "If you need to match large terminology lists, you can also use the `PhraseMatcher` and create `Doc` objects instead of token patterns, which is much more efficient overall."

```python
from spacy.matcher import PhraseMatcher
matcher = PhraseMatcher(nlp.vocab, attr="LOWER")      # case-insensitive
patterns = [nlp.make_doc(t) for t in terms]            # "Only run nlp.make_doc to speed things up"
matcher.add("SKILL", patterns)
for match_id, start, end in matcher(doc):
    span = doc[start:end]
```
- `attr="LOWER"` matches on lowercase token text. `attr="SHAPE"` matches by shape (the docs' IP-address example).
- Use it for the project's term lists: skill words, workplace topics ("work life balance", "remote work", "career growth") and benefit terms.

## EntityRuler: rule-based NER
> "The `EntityRuler` is a component that lets you add named entities based on pattern dictionaries, which makes it easy to combine rule-based and statistical named entity recognition for even more powerful pipelines."

Pattern types:
1. Phrase patterns: `{"label": "ORG", "pattern": "Apple"}`
2. Token patterns: `{"label": "GPE", "pattern": [{"LOWER": "san"}, {"LOWER": "francisco"}]}`

```python
nlp = spacy.load("en_core_web_sm")
ruler = nlp.add_pipe("entity_ruler")          # added after "ner" by default
patterns = [{"label": "ORG", "pattern": "MyCorp Inc."}]
ruler.add_patterns(patterns)
doc = nlp("MyCorp Inc. is a company in the U.S.")
```
- When the ruler is added **after** `ner`, it does not overwrite existing entities unless `overwrite_ents=True` is set. To give rules priority, add it with `before="ner"`.
- Validate patterns: `nlp.add_pipe("entity_ruler", config={"validate": True})`.
- Patterns can carry an `id` to normalize variants (e.g. "Amazon", "Amazon.com", "AMZN" share `id: "amazon"`), which gives `ent.ent_id_`.
- Save/load: `ruler.to_disk("./patterns.jsonl")`, `nlp.add_pipe("entity_ruler").from_disk("./patterns.jsonl")` (JSONL, one pattern per line).

## Project plan
- `pipeline/patterns/skills.jsonl`: built from `pipeline/patterns/skills.txt` (see knowledge/data-engineer/skill-vocabulary.md). Every skill becomes a `SKILL` **token pattern**: `{"label": "SKILL", "pattern": [{"LOWER": "power"}, {"LOWER": "bi"}]}`, or `ORTH` for the case-sensitive `R` and `C`. Token patterns are used rather than phrase patterns because phrase patterns made the EntityRuler run each pattern through the whole pipeline (spaCy warning W012), which was slow. Add the EntityRuler `before="ner"` so `SKILL` wins over a wrong `ORG` on "Python"/"AWS".
- **Not built (on purpose):** `ORG` patterns from `company_name`. Leaving them out keeps the ORG-vs-`company_name` agreement rate a measure of the model itself. Adding them would raise ORG recall but make that metric circular.
- `JOB_TITLE` patterns live in a **separate EntityRuler placed after `ner`**, so they do not block model entities. Patterns as in (docs/02-spacy.md §2.2): `[{"LOWER": {"IN": ["senior","junior","lead"]}, "OP": "?"}, {"POS": "PROPN", "OP": "*"}, {"LOWER": {"IN": ["engineer","analyst","manager","developer","scientist","nurse","designer"]}}]`.
- displaCy colors: give `SKILL` (and `JOB_TITLE`) a color in `options["colors"]`.
