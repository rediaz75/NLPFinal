---
name: python-programming
description: "Write clean, typed, testable Python 3.12 for the build pipeline and the shared nlp_core module. Use when writing or reviewing any .py file in pipeline/ or site/py/."
---
# Python Programming (project conventions)

- Target **Python 3.12** (Netlify `PYTHON_VERSION`, see `../../../knowledge/netlify-engineer/build-image-and-python.md`). Code in `site/py/nlp_core.py` must also run in Pyodide (CPython 3.13 in Pyodide 314): standard library + `nltk` only, no file writes outside `/tmp`, no threads, no subprocess.
- Type hints on public functions. Pure functions where possible: `analyze(text: str) -> dict`.
- Entry point: `python pipeline/build_data.py --out site/data` (defaults: `--sample 10000 --spacy-sample 2000 --reviews 20000`; seed 42). Use `argparse`, `logging` (not print), and `pathlib.Path`.
- Determinism: fixed seeds, `sorted()` before writing, `json.dump(..., ensure_ascii=False, indent=None, separators=(",", ":"))`.
- Errors: fail the build loudly (`sys.exit(1)` with a clear message) rather than shipping empty JSON.
- Style: `ruff` defaults, functions under ~40 lines, no global state except loaded models/lexicons cached at module level.
- Every module gets a test in `tests/` (see the pytest-testing skill).
