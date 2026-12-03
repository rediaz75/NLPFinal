# Pyodide in a Web Worker

Source: https://pyodide.org/en/stable/usage/webworker.html

> "Pyodide requires a module-type worker because `pyodide.asm.mjs` is an ES module. Classic workers using `importScripts()` are not supported."

> "A lot of Python programs do long-running synchronous computations. Running them in the main thread blocks the UI. Using a web worker is advantageous because the Python code runs in a separate thread from your UI and does not impact your application's responsiveness."

> "since workers run in a separate global context, you cannot directly share globals between a worker and the main thread. In particular, a worker cannot directly manipulate the DOM."

## Worker (from the docs, version pinned)
```js
// webworker.mjs
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
let pyodideReadyPromise = loadPyodide();
self.onmessage = async (event) => {
  const pyodide = await pyodideReadyPromise;
  const { id, python, context } = event.data;
  await pyodide.loadPackagesFromImports(python);
  const dict = pyodide.globals.get("dict");
  const globals = dict(Object.entries(context));
  try {
    const result = await pyodide.runPythonAsync(python, { globals });
    self.postMessage({ result, id });
  } catch (error) {
    self.postMessage({ error: error.message, id });
  }
};
```
Create it with `new Worker("./webworker.mjs", { type: "module" })`. The docs' `workerApi.mjs` gives each message a unique `id` and resolves a Promise when the matching response arrives (`asyncRun(script, context)`).

## Project design
1. On page load (or when the user first focuses the job-description field), start the worker. In it: `loadPyodide()` → `loadPackage("nltk")` → fetch and unpack `nltk_data.zip` → fetch `skill_vocab.json` → fetch `nlp_core.py` and write it to the virtual FS → `import nlp_core`.
2. Main thread sends `{id, text}`. The worker runs `nlp_core.analyze(text, skill_vocab)` and returns a **JSON string** (`json.dumps`). This avoids PyProxy lifetime issues across `postMessage`.
3. Show a progress state ("Loading Python… / Loading NLTK… / Ready"). The first load downloads several MB.
4. Never block the main thread. Errors come back as `{error}` and are shown inline.
