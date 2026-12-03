# UI for "Analyze Your Own Review"

Source: https://pyodide.org/en/stable/usage/webworker.html (worker pattern); see knowledge/pyodide-engineer for the worker internals.

> "a worker cannot directly manipulate the DOM."

So the UI sends text to the worker and renders whatever JSON comes back.

```js
import { asyncRun } from "./workerApi.mjs";   // pyodide-engineer owns this module
const { result, error } = await asyncRun("analyze(text)", { text });
```

## States to design
| State | UI |
|-------|----|
| Not started | Textarea + "Analyze" button. A note says Python loads on first use (a few MB). |
| Loading | Progress text: "Loading Python… → Loading NLTK… → Ready" (`aria-live`) |
| Running | Button disabled and a spinner. Must not freeze the page (the worker guarantees this). |
| Done | Tokens (first 50), top words, bigrams, VADER neg/neu/pos/compound with label |
| Error | Inline message plus a "Try again" button. Never a blank panel. |

Limit input to about 5,000 characters, and show a counter.
