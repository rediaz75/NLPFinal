# Accessible Charts

Source: https://www.chartjs.org/docs/latest/general/accessibility.html

> "Chart.js charts are rendered on user provided `canvas` elements. Thus, it is up to the user to create the `canvas` element in a way that is accessible. The `canvas` element has support in all browsers and will render on screen but the `canvas` content will not be accessible to screen readers."

> "With `canvas`, the accessibility has to be added with ARIA attributes on the `canvas` element or added using internal fallback content placed within the opening and closing canvas tags."

Good:
```html
<canvas id="goodCanvas1" width="400" height="100" aria-label="Hello ARIA World" role="img"></canvas>
<canvas id="okCanvas2" width="400" height="100"><p>Hello Fallback World</p></canvas>
```
Bad: a canvas without a role/label, or fallback text like "Your browser does not support the canvas element."

## Project rules
- Every chart: `role="img"` plus an `aria-label` that states the main finding ("Top cons words: management, pay, hours").
- Every chart has a "Show data" `<table>` with the same numbers (keyboard-reachable `<details>`).
- Sentiment colors must not be the only signal: also show labels ("positive/neutral/negative") and numbers.
- The job-description textarea has a visible `<label>`. Results go into an `aria-live="polite"` region.
