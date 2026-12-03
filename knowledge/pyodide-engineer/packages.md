# Packages in Pyodide

Sources:
- https://pyodide.org/en/stable/usage/packages-in-pyodide.html
- https://pyodide.org/en/stable/usage/loading-packages.html
- https://github.com/pyodide/pyodide/issues?q=spacy

## What's built in (stable 314.0.8)
> "This is the list of Python packages included with the current version of Pyodide. These packages can be loaded with `pyodide.loadPackage()` or `micropip.install()`. ... Pure Python packages with wheels on PyPI can be loaded directly from PyPI with `micropip.install()`."

| Package | In Pyodide 314.0.8? |
|---------|--------------------|
| **nltk** | ✅ **3.9.4** |
| regex | ✅ 2026.3.32 (nltk dependency) |
| numpy / pandas / scikit-learn | ✅ (not needed for our panel) |
| **spacy** | ❌ not in the list |
| thinc, cymem, preshed, murmurhash, blis, srsly | ❌ not in the list (spaCy's compiled dependencies) |

Pyodide PRs that tried to add spaCy were closed without being merged: #368 "WIP: Add spacy" (2020), #734 "ENH: Add package spaCy" (closed Dec 2024), #4108 "Add spacy and required packages" (draft, closed Jun 2025). Issue #4095 "Can you add spacy ?" was closed. **Conclusion: spaCy cannot run in the browser. Never promise it.**

## Loading packages
> "Only the Python standard library is available after importing Pyodide. To use other packages, you'll need to load them using either: `micropip.install()` (Python) for pure Python packages with wheels as well as Pyodide packages ... or `pyodide.loadPackage()` (Javascript) for packages built with Pyodide. This is a function with less overhead but also more limited functionality."

> "the general advice is to use `micropip.install()` for everything except ... to load micropip itself, [or] when you are optimizing for size, do not want to install the micropip package, and do not need to install packages from PyPI with dependency resolution."

For us, nltk is a built-in Pyodide package, so **`pyodide.loadPackage("nltk")`** is enough and skips downloading micropip:
```js
const pyodide = await loadPyodide();
await pyodide.loadPackage("nltk");            // also loads its deps (regex, etc.) from the lockfile
```
- "When you request a package from the official repository, all of the package's dependencies are also loaded."
- `loadPackage()` returns a Promise and accepts a list: `await pyodide.loadPackage(["nltk"])`.
- `pyodide.loadPackagesFromImports(code)` only downloads packages included in the Pyodide distribution, not PyPI ones.
- Loading a package twice is not permitted.
- micropip checks wheel hashes against PyPI. Wheels from other URLs need CORS headers.
