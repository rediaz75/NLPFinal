# Downloading and Deploying Pyodide

Source: https://pyodide.org/en/stable/usage/downloading-and-deploying.html

## CDN (recommended for us)
| Channel | indexURL | Comments |
|---------|----------|----------|
| Latest release | `https://cdn.jsdelivr.net/pyodide/v314.0.8/full/` | "Recommended, cached by the browser" |
| Dev (`main`) | `https://cdn.jsdelivr.net/pyodide/dev/full/` | Not cached; testing only. **Never use in production.** |

Variants: `<version>/full/` (default) and `<version>/debug/` (unminified `pyodide.asm.mjs`).

## Self-hosting (fallback)
- GitHub releases: `pyodide-314.0.8.tar.bz2` is the full distribution ("quite large (200+ megabytes)"). `pyodide-core-314.0.8.tar.bz2` is the minimal set.
- "Any service that hosts static files and that correctly sets the WASM MIME type and CORS headers will work."
- Core files: `pyodide.mjs` (loader, exports `loadPyodide`), `pyodide.asm.mjs` + `pyodide.asm.wasm` (runtime), `python_stdlib.zip`, `pyodide-lock.json` ("Necessary in all cases"), plus `*.whl` package wheels.

## Decision for this project
- **Load Pyodide from the jsDelivr CDN, pinned to v314.0.8.** It is browser-cached, adds nothing to the Netlify deploy, and needs no WASM MIME configuration on our side.
- The "everything on Netlify" rule concerns **our servers**: there are none. A public CDN for a static library is like loading Chart.js from a CDN. If the team decides even CDNs are off-limits, self-host `pyodide-core` + the nltk/regex wheels under `site/pyodide/` and confirm Netlify serves `.wasm` as `application/wasm` (coordinate with netlify-engineer on `[[headers]]`).
