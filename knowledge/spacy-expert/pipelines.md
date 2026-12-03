# Processing Pipelines

Source: https://spacy.io/usage/processing-pipelines

## Process many texts with `nlp.pipe`
Stream texts through `nlp.pipe` instead of calling `nlp()` in a loop:
```python
docs = nlp.pipe(texts, batch_size=1000)
# Default batch size is `nlp.batch_size` (typically 1000)
docs = nlp.pipe(texts, n_process=2, batch_size=2000)
```
- Multiprocessing: `nlp.pipe(texts, n_process=4)`, or `n_process=-1` for all CPUs ("use with caution!").
- The docs warn: "starting many processes with multiprocessing can add a lot of overhead", especially with the `spawn` start method. "For shorter tasks and in particular with spawn, it can be faster to use a smaller number of processes with a larger batch size. The optimal batch_size setting will depend on the pipeline components, the length of your documents, the number of processes and how much memory is available."
- Project default on Netlify: `n_process=1`, `batch_size=256–1000`. Measure before raising `n_process`.
- To keep metadata (review id, firm) aligned, use `nlp.pipe(((text, ctx) for ...), as_tuples=True)`.

## Disabling, excluding and modifying components
> "If you don't need a particular component of the pipeline – for example, the tagger or the parser, you can disable or exclude it. This can sometimes make a big difference and improve loading and inference speed."

1. **Disable**: "The component and its data will be loaded with the pipeline, but it will be disabled by default and not run". Re-enable with `nlp.enable_pipe`.
2. **Exclude**: don't load the component and its data at all.

```python
nlp = spacy.load("en_core_web_sm", exclude=["senter"])         # never needed here
with nlp.select_pipes(disable=["tagger", "parser", "lemmatizer"]):
    doc = nlp("I won't be tagged and parsed")                    # NER-only pass
disabled = nlp.select_pipes(disable="ner")
doc = nlp("I won't have named entities")
disabled.restore()
```

## Dependencies between components (project notes)
- `doc.noun_chunks` needs the **parser**.
- `token.lemma_` needs `tagger` + `attribute_ruler` + `lemmatizer` (the English lemmatizer is rule-based and uses POS).
- `doc.ents` needs `ner`, plus `tok2vec`, which the trained components share.
- In practice: one full pass is simpler than several partial passes. Use `select_pipes` only when a pass needs just NER, or just the parser.
