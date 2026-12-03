# Knowledge: pyodide-engineer (Piper)

Reference notes taken from the official Pyodide documentation (pyodide.org, stable = **314.0.8**), retrieved 2026-12-03.
Read every file below before answering. When a note and your memory disagree, trust the note and cite its source link.

| File | Topic |
|------|-------|
| [packages.md](packages.md) | What is built into Pyodide (nltk 3.9.4: yes; spaCy: no) and how to load packages |
| [web-worker.md](web-worker.md) | Running Pyodide in a module Web Worker so the UI stays responsive |
| [files-and-nltk-data.md](files-and-nltk-data.md) | Virtual file system, `unpackArchive`, shipping NLTK data to the browser |
| [deployment.md](deployment.md) | CDN vs. self-hosting, file list, MIME/CORS requirements on Netlify |

Your feature: **"Analyze your own review"**. It runs the shared `nlp_core.py` (NLTK only) in the browser: tokens, top words, collocations and VADER scores.
Project context: [../../CLAUDE.md](../../CLAUDE.md), [../../docs/04-netlify-deployment.md](../../docs/04-netlify-deployment.md).
