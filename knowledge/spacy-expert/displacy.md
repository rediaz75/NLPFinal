# displaCy Visualizers

Source: https://spacy.io/usage/visualizers

- Styles: `dep` (dependency parse), `ent` (entities), `span` (overlapping spans).
- `displacy.serve(doc, style="ent")` spins up a web server. **We do not use it**: Netlify has no server.
- `displacy.render(docs, style="ent", page=True, minify=True)` "works the same way, but returns a string containing the markup". **Use this at build time** to write static HTML for sample posting excerpts.
- Entity options: `ents` (which labels to show) and `colors` (label → color, needed for custom labels like `SKILL`).
- Long texts: pass `list(doc.sents)` to render one visualization per sentence.
- Titles: `doc.user_data["title"] = "..."`.

## Manual data format (for client-side rendering)
"If you set `manual=True` on either `render()` or `serve()`, you can pass in data in displaCy's format as a dictionary". Helpers: `displacy.parse_ents`, `displacy.parse_deps`, `displacy.parse_spans`.
```python
{"text": "But Google is starting from behind.",
 "ents": [{"start": 4, "end": 10, "label": "ORG"}],
 "title": None}
```

## Web-app advice from the docs
> "If you want to use the visualizers as part of a web application ... it's not recommended to only wrap and serve the displaCy renderer. Instead, you should only rely on the server to perform spaCy's processing capabilities, and use a client-side implementation like displaCy.js to render the JSON-formatted output."

For us the "server" is the **Netlify build**. Write `parse_ents`-style JSON into `site/data/samples.json` (or pre-rendered HTML from `displacy.render`), and let the front end display it.
