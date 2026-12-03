# Showing spaCy Entities in a Static Page

Source: https://spacy.io/usage/visualizers (Rendering data manually; Using displaCy in a web application)

The build (spacy-expert) writes `samples.json` in displaCy's manual format:
```json
{"text": "But Google is starting from behind.",
 "ents": [{"start": 4, "end": 10, "label": "ORG"}],
 "title": null}
```
`start`/`end` are **character offsets** into `text`.

> "it's not recommended to only wrap and serve the displaCy renderer. Instead, you should only rely on the server to perform spaCy's processing capabilities, and use a client-side implementation ... to render the JSON-formatted output."

## Client-side rendering recipe (no library needed)
1. Sort `ents` by `start`. Walk the text and emit plain text nodes and `<mark class="ent ent-ORG" data-label="ORG">…</mark>` for each entity.
2. Build DOM nodes with `textContent`, never `innerHTML` with posting text (XSS safety: postings and pasted text are untrusted content).
3. Add a legend for the labels shown (`ORG`, `GPE`, `LOC`, custom `SKILL`).
4. Alternative: the build can write displaCy's pre-rendered HTML (`displacy.render(..., style="ent", page=False)`). Only insert it if spacy-expert confirms the text was HTML-escaped.

Job descriptions pasted by the user get **no spaCy entities** (spaCy cannot run in the browser). Say so in the UI: "Entity highlighting is shown for dataset samples; your pasted posting is analyzed with NLTK in your browser."
