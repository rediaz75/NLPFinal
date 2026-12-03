# Named Entity Recognition

Source: https://spacy.io/usage/linguistic-features#named-entities

> "spaCy features an extremely fast statistical entity recognition system, that assigns labels to contiguous spans of tokens. The default trained pipelines can identify a variety of named and numeric entities, including companies, locations, organizations and products."

> "A named entity is a 'real-world object' that's assigned a name – for example, a person, a country, a product or a book title. spaCy can recognize various types of named entities in a document, by asking the model for a prediction. Because models are statistical and strongly depend on the examples they were trained on, this doesn't always work perfectly and might need some tuning later, depending on your use case."

## Accessing entities
> "The standard way to access entity annotations is the `doc.ents` property, which produces a sequence of `Span` objects. The entity type is accessible either as a hash value or as a string, using the attributes `ent.label` and `ent.label_`."

```python
doc = nlp("Amazon pays well in Seattle but the warehouse in Leeds is chaotic.")
for ent in doc.ents:
    print(ent.text, ent.start_char, ent.end_char, ent.label_)
```
- Token-level: `token.ent_iob_` (`B` = begins, `I` = inside, `O` = outside) and `token.ent_type_`.
- Labels for `en_core_web_sm` are listed in [en-core-web-sm.md](en-core-web-sm.md). ENTS_F is 0.84 on OntoNotes; expect lower on informal review text.

## Project usage (review dataset)
- The Glassdoor data already has structured `firm`, `location` and `job_title` columns. Those are the **ground truth** for the companies, locations and titles views.
- Run NER on `headline`/`pros`/`cons` to find **other** organizations (competitors, clients, tools tagged `ORG`) and places mentioned in the text.
- Evaluation idea: how often an `ORG` entity in a review matches its own `firm` after normalization. Report the precision of `ORG` on a hand-checked sample of 50.
- Never publish `PERSON` entities (they may name real managers). Filter them out of all JSON output.
