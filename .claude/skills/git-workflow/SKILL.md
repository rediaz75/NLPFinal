---
name: git-workflow
description: "Branch, commit and push conventions for the team: small commits, clear messages, no secrets or large data files in git, deploy previews per PR. Use when committing or preparing a PR."
---
# Git Workflow

Read first: `../../../knowledge/orchestrator/project-decisions.md`.

- One branch per task (`feat/nltk-stage`, `fix/worker-timeout`); PRs get Netlify Deploy Previews.
- Commit messages: imperative subject ≤ 72 chars, body says why.
- Never commit: the full Parquet, `nltk_data/`, `build/cache/`, `.env`. Do commit: `site/py/nltk_data.zip` (small), the small fallback samples, `pipeline/patterns/skills.txt`, fixtures.
- `site/data/*.json` are build outputs: generated on Netlify; commit only if the orchestrator decides to snapshot them for the report.
- Run `pytest -q -m "not slow"` before pushing.
