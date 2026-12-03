---
name: static-frontend
description: "Build the static site in site/ with plain HTML, CSS and ES modules (no framework, no server): fetch site/data/*.json, render views, wire the Pyodide worker. Use for any file under site/ except site/py/."
---
# Static Front End

Read first: `../../../knowledge/frontend-viz/` (all files).

- Plain `index.html` + `app.js` (ES module) + `styles.css`. No build tool required; Netlify publishes `site/` as-is.
- Views (tabs or sections): Overview, Top Skills, Words & Phrases, Companies (with employer sentiment from reviews), Locations, Job Titles, Entity Highlights (samples), **Find Skills for Job Posting** (paste text), Resources page.
- Every panel shows a library badge from the JSON `library` field: **NLTK**, **spaCy** or **spaCy + NLTK**.
- Data: `const data = await (await fetch("/data/top_words.json")).json()`; fetch lazily per tab.
- Render pasted and dataset text with `textContent` only. Never `innerHTML` with posting text.
- CDN scripts pinned to versions (Chart.js `@4`, Pyodide `v314.0.8`). Add `<link rel="preconnect" href="https://cdn.jsdelivr.net">`.
- Footer shows attribution from `meta.json` (CC BY-SA 4.0 for postings-derived data) and links to the Resources page.
