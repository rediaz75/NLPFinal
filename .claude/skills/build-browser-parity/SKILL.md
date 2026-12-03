---
name: build-browser-parity
description: "Keep NLTK results identical between the Netlify build (CPython) and the browser (Pyodide) via one shared nlp_core.py, pinned versions and parity tests. Use when changing nlp_core, NLTK versions or nltk_data."
---
# Build ↔ Browser Parity

Read first: `../../../knowledge/qa-evaluator/parity-testing.md`, `../../../knowledge/pyodide-engineer/packages.md`.

- **One file**: `pipeline/nlp_core.py` is the source; the build copies it to `site/py/nlp_core.py`. Never edit the copy.
- **Pin** `nltk==3.9.4` in `requirements.txt` (Pyodide 314.0.8 ships 3.9.4). Changing the Pyodide version means rechecking this.
- Same NLTK data files in `nltk_data/` and `nltk_data.zip`.
- `nlp_core` imports only stdlib + nltk; no spaCy, pandas or numpy.
- Parity test: fixture job descriptions + `skill_vocab.json` → JSON from CPython vs. Pyodide (Node) must match; floats within 1e-9.
- If parity fails: diff versions first, then data files, then tokenizer regex (Python `re` is identical in Pyodide).
