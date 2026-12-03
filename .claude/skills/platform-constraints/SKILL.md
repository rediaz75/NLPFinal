---
name: platform-constraints
description: "Check any design idea against the hard limits: Netlify-only static hosting, no Python Functions, spaCy not in Pyodide, build time and file-size budgets. Use before accepting a design, feature or library."
---
# Platform Constraints (veto checklist)

Read first: `../../../knowledge/netlify-engineer/functions-what-not-to-use.md`, `../../../knowledge/pyodide-engineer/packages.md`, `../../../knowledge/orchestrator/project-decisions.md`.

Reject or redesign if the idea needs:
- [ ] An outside server, API, database or paid service → **no** (Netlify only).
- [ ] Python in a Netlify Function → **no** (TS/JS only; Go-via-Lambda deprecated, rejected from July 1, 2027).
- [ ] spaCy (or any package not in Pyodide 314.0.8's list) in the browser → **no**.
- [ ] Build work beyond the budget (target < 10 min total) → sample smaller.
- [ ] A JSON file > 1 MB or a first-load page > ~2 MB before Pyodide → split or trim.
- [ ] Secrets in the build → avoid (the dataset needs none).
Say which box failed and propose the static/build-time alternative.
