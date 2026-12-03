# Build ↔ Browser Parity

Sources:
- Pyodide package list (nltk 3.9.4): https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- Pyodide in Node (mountNodeFS): https://pyodide.org/en/stable/usage/accessing-files.html

Goal: `nlp_core.analyze(text, skill_vocab)` returns identical JSON in CPython (build) and in Pyodide (browser).

1. Pin `nltk==3.9.4` in `requirements.txt` to match the Pyodide build. Version drift is the main parity risk.
2. Fixture file `tests/fixtures/parity_postings.json` with 20 short job descriptions (tech tokens like C++, C#, .NET, Node.js; multi-word skills; bullets; HTML remnants).
3. CPython: `pytest tests/test_nlp_core.py` writes the expected outputs.
4. Pyodide: a Node script (`npm i pyodide`) loads nltk, mounts the repo with `mountNodeFS`, runs the same fixture, and compares with the expected JSON. Collocation scores are compared at 1e-9.
5. Browser smoke test: the Playwright test in playwright.md checks one fixture end to end.
