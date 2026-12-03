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
- Labels for `en_core_web_sm` are listed in [en-core-web-sm.md](en-core-web-sm.md). ENTS_F is 0.84 on OntoNotes; expect lower on job-posting text (lists, bullets, tool names).

## Project usage (job postings)
- The postings already have structured `company_name`, `location` and `title` columns. Those are the **ground truth** for the companies, locations and titles views.
- Run NER on `description` to find **other** organizations (clients, partners, tools tagged `ORG`) and places mentioned in the text ("travel to Chicago", "remote within the US").
- The small model tags tech products as `ORG` ("Python", "AWS"). Filter `ORG` entities against the skill vocabulary.
- Evaluation: how often an `ORG` in a description matches its own `company_name` after normalization. Also report `ORG` precision on a hand-checked sample of 50 postings.
- Never publish `PERSON` entities (they may name real recruiters or hiring managers). Filter them out of all JSON output.
