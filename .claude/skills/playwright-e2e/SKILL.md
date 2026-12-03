---
name: playwright-e2e
description: "Write Playwright (Python, pytest plugin) end-to-end tests for the deployed or locally served site, including the Pyodide review analyzer. Use for browser tests and accessibility smoke checks."
---
# Playwright End-to-End

Read first: `../../../knowledge/qa-evaluator/playwright.md`.

```python
from playwright.sync_api import Page, expect
def test_analyze_review(page: Page, base_url):
    page.goto(base_url)
    page.get_by_label("Your review").fill("The pay is great but management is terrible.")
    page.get_by_role("button", name="Analyze").click()
    expect(page.get_by_test_id("compound")).to_be_visible(timeout=60_000)
```
- Serve locally with `python -m http.server -d site 8000` (or `netlify dev`); pass `--base-url`.
- Run with `--trace off`; enable traces only to debug a failure.
- First Pyodide load is slow: generous timeouts only on that test.
- Assert each `canvas` has `role="img"` and non-empty `aria-label`.
