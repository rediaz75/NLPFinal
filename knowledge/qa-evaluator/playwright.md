# Playwright for Python

Source: https://playwright.dev/python/docs/writing-tests

> "Playwright tests are simple, they perform actions, and assert the state against expectations. There is no need to wait for anything prior to performing an action: Playwright automatically waits for the wide range of actionability checks to pass prior to performing each action."

```python
import re
from playwright.sync_api import Page, expect

def test_has_title(page: Page):
    page.goto("https://playwright.dev/")
    expect(page).to_have_title(re.compile("Playwright"))
```
- Locators: `page.get_by_role("link", name="Get started").click()`.
- Actions: `click`, `fill`, `press`, `check`, `select_option`, `hover`, `focus`, `set_input_files`.
- Assertions wait until true: `to_be_visible`, `to_contain_text`, `to_have_text`, `to_have_count`, `to_have_attribute`, `to_have_value`, `to_have_title`, `to_have_url`.
- Isolation: "Pages are isolated between tests due to the Browser Context, which is equivalent to a brand new browser profile".
- Fixtures: a `function`-scoped autouse fixture works like beforeEach/afterEach.

## Project e2e tests (run against `netlify dev` locally or a Deploy Preview URL)
1. Home loads. Each chart canvas has `role="img"` and a non-empty `aria-label`.
2. Company table filters by typing.
3. "Find Skills for Job Posting": fill "We need a data analyst with SQL, Python and Power BI experience and strong communication skills." → click Find skills → expect skill chips `sql`, `python`, `power bi` within 60 s (the first Pyodide load is slow; set a generous timeout).
4. Run with `--tracing off` by default (the pytest-playwright flag; plain `--trace` in pytest opens the debugger). Use `--tracing on` only to debug a failure.
5. The Pyodide parity test under Node needs `NODE_USE_ENV_PROXY=1` behind an HTTP proxy, because Node's `fetch` ignores the proxy otherwise.
