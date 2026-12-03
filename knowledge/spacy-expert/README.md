# Knowledge: spacy-expert (Lexi)

Reference notes taken from the official spaCy documentation (spacy.io), retrieved 2026-12-03.
Read every file below before answering. When a note and your memory disagree, trust the note and cite its source link.

| File | Topic |
|------|-------|
| [en-core-web-sm.md](en-core-web-sm.md) | The `en_core_web_sm` 3.8.0 package: components, labels, accuracy, install URL |
| [pipelines.md](pipelines.md) | `nlp.pipe`, batch size, multiprocessing, disabling/excluding components |
| [entities.md](entities.md) | Named entity recognition: `doc.ents`, labels, token IOB |
| [noun-chunks-lemmas-deps.md](noun-chunks-lemmas-deps.md) | Noun chunks, lemmatizer, navigating the dependency tree |
| [entityruler-phrasematcher.md](entityruler-phrasematcher.md) | `EntityRuler` patterns and `PhraseMatcher` term lists |
| [displacy.md](displacy.md) | displaCy: `render`, manual data format, web-app advice |

Hard constraint: spaCy runs **only in the Netlify build** (Python). It is not available in Pyodide (see knowledge/pyodide-engineer/packages.md).
Project context: [../../CLAUDE.md](../../CLAUDE.md), [../../docs/02-spacy.md](../../docs/02-spacy.md).
