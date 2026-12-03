# Build ↔ Browser Parity

Sources:
- Pyodide package list (nltk 3.9.4): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide in Node (mountNodeFS): https://pyodide.org/en/stable/usage/accessing-files.html

Goal: `nlp_core.analyze(text)` returns identical JSON in CPython (build) and in Pyodide (browser).

1. Pin `nltk==3.9.4` in `requirements.txt` to match the Pyodide build. Version drift is the main parity risk.
2. Fixture file `tests/fixtures/parity_reviews.json` with 20 short reviews (negations, ALL CAPS, "!!!", tech tokens like C++).
3. CPython: `pytest tests/test_nlp_core.py` writes the expected outputs.
4. Pyodide: a Node script (`npm i pyodide`) loads nltk, mounts the repo with `mountNodeFS`, runs the same fixture, and compares with the expected JSON. VADER floats are compared at 1e-9.
5. Browser smoke test: the Playwright test in playwright.md checks one fixture end to end.
