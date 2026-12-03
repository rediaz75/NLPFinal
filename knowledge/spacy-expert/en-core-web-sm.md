# en_core_web_sm (v3.8.0)

Source: https://spacy.io/models/en#en_core_web_sm

> "English pipeline optimized for CPU. Components: tok2vec, tagger, parser, senter, ner, attribute_ruler, lemmatizer."

| Field | Value |
|-------|-------|
| Latest version | `3.8.0` |
| Size | **12 MB** |
| Genre | written web text (blogs, news, comments) |
| Components | tok2vec, tagger, parser, senter, attribute_ruler, lemmatizer, ner |
| Active pipeline | tok2vec, tagger, parser, attribute_ruler, lemmatizer, ner (`senter` ships **disabled**; the parser sets sentence boundaries) |
| Vectors | 0 keys, 0 unique vectors (no word vectors, so `.similarity()` is not meaningful) |
| Download (wheel) | https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl |
| Training sources | OntoNotes 5, ClearNLP dependency conversion, WordNet 3.0 |
| License | MIT |

## Accuracy (from the model card)
| Metric | Score |
|--------|-------|
| TAG_ACC (fine-grained POS) | 0.97 |
| SENTS_F | 0.91 |
| DEP_UAS / DEP_LAS | 0.92 / 0.90 |
| ENTS_P / ENTS_R / ENTS_F | **0.84 / 0.84 / 0.84** |

For comparison: `en_core_web_md` is 31 MB (ENTS_F 0.85), `en_core_web_lg` is 382 MB (0.86), and `en_core_web_trf` is 436 MB (0.90, roberta-base). **Use `sm`**: it is the only one that fits a fast Netlify build, and the F-score gain from larger models is small.

## NER label scheme
`CARDINAL, DATE, EVENT, FAC, GPE, LANGUAGE, LAW, LOC, MONEY, NORP, ORDINAL, ORG, PERCENT, PERSON, PRODUCT, QUANTITY, TIME, WORK_OF_ART`. Use `spacy.explain(label)` for descriptions.
Project-relevant labels: `ORG` (companies), `GPE`/`LOC` (locations), `PRODUCT`, `MONEY`, `PERSON` (recruiters named in postings: do not display these, for privacy).

## Install in requirements.txt (no `spacy download` step needed)
```
spacy>=3.8,<3.9
en_core_web_sm @ https://github.com/explosion/spacy-models/releases/download/en_core_web_sm-3.8.0/en_core_web_sm-3.8.0-py3-none-any.whl
```
The model's minor version must match spaCy's minor version (3.8.x ↔ 3.8.0).
