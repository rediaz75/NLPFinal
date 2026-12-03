---
name: web-accessibility
description: "Make the site usable with keyboard and screen readers (WCAG 2.2 AA): accessible canvas charts, labels, live regions, contrast, focus. Use when building or testing UI."
---
# Web Accessibility

Read first: `../../../knowledge/frontend-viz/accessibility.md`. Standard: WCAG 2.2 AA (https://www.w3.org/TR/WCAG22/).

- `<canvas role="img" aria-label="...main finding...">` for every chart + a `<details><summary>Show data</summary><table>` twin.
- Landmarks: `header`, `nav`, `main`, `footer`; one `h1`; logical heading order.
- Tabs: real `<button>`s, `aria-selected`, arrow-key support, or simply sections with anchor links.
- The job-description textarea has a visible `<label>`; results area `aria-live="polite"`; loading progress announced.
- Contrast ≥ 4.5:1 for text; never color-only sentiment (add words/icons).
- Visible focus outline; everything reachable by Tab; respects `prefers-reduced-motion`.
- QA checks: Playwright asserts `role`/`aria-label` presence; optional axe-core run.
