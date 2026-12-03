---
name: playwright-e2e
description: "Write Playwright (Python, pytest plugin) end-to-end tests for the deployed or locally served site, including the Pyodide 'Find Skills for Job Posting' feature. Use for browser tests and accessibility smoke checks."
---
# Playwright End-to-End

Read first: `../../../knowledge/qa-evaluator/playwright.md`.

```python
from playwright.sync_api import Page, expect
def test_find_skills(page: Page, base_url):
    page.goto(base_url)
    page.get_by_label("Paste the job description text").fill("Data analyst with SQL, Python and Power BI experience.")
    page.get_by_role("button", name="Find skills").click()
    expect(page.get_by_test_id("skill-chips")).to_contain_text("power bi", timeout=60_000)
```
- Serve locally with `python -m http.server -d site 8000` (or `netlify dev`); pass `--base-url`.
- Run with `--tracing off` (pytest-playwright's flag; pytest's own `--trace` opens the debugger); use `--tracing on` only to debug a failure.
- First Pyodide load is slow: generous timeouts only on that test.
- Assert each `canvas` has `role="img"` and non-empty `aria-label`; every panel shows an NLTK/spaCy badge; the Resources page link works.
