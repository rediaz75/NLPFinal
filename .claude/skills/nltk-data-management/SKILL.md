---
name: nltk-data-management
description: "Download, pin, cache and package NLTK data (punkt_tab, stopwords, vader_lexicon) for the Netlify build and as nltk_data.zip for Pyodide. Use when NLTK raises LookupError or when packaging data for the browser."
---
# NLTK Data Management

Read first: `../../../knowledge/nltk-expert/data-downloads.md`, `../../../knowledge/pyodide-engineer/files-and-nltk-data.md`.

## Build
```bash
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords vader_lexicon
export NLTK_DATA=$PWD/nltk_data
```
- Set `NLTK_DATA` in `netlify.toml` `[build.environment]`. Cache `nltk_data/` between builds if build time matters.
- `LookupError: Resource punkt_tab not found` means the env var or path is wrong, not a missing package on PyPI.

## Browser bundle
- Zip only what the browser needs: `corpora/stopwords/english`, `sentiment/vader_lexicon.zip`, (`tokenizers/punkt_tab/english/` only if `word_tokenize` is used in the browser). Target < 1 MB.
- Ship as `site/py/nltk_data.zip`; in Pyodide: `pyodide.unpackArchive(buf, "zip", {extractDir: "/nltk_data"})`, then `nltk.data.path.insert(0, "/nltk_data")`.
- Never call `nltk.download()` in the browser.
