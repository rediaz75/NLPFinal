---
name: pyodide-runtime
description: "Load Pyodide 314.0.8 from the jsDelivr CDN in a module Web Worker, load nltk, unpack nltk_data.zip, run nlp_core.analyze and return JSON to the page. Use for any browser-side Python work."
---
# Pyodide Runtime

Read first: every file in `../../../knowledge/pyodide-engineer/`.

```js
// site/worker.mjs  (type: "module")
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";
const ready = (async () => {
  const py = await loadPyodide();
  await py.loadPackage("nltk");
  const zip = await (await fetch("/py/nltk_data.zip")).arrayBuffer();
  py.unpackArchive(zip, "zip", { extractDir: "/nltk_data" });
  py.FS.writeFile("/home/pyodide/nlp_core.py", await (await fetch("/py/nlp_core.py")).text());
  await py.runPythonAsync("import nltk; nltk.data.path.insert(0,'/nltk_data'); import nlp_core");
  return py;
})();
self.onmessage = async ({ data: { id, text } }) => {
  try { const py = await ready; py.globals.set("text", text);
    self.postMessage({ id, result: await py.runPythonAsync("import json; json.dumps(nlp_core.analyze(text))") });
  } catch (e) { self.postMessage({ id, error: String(e) }); }
};
```
- Lazy-load: create the worker on first click or first focus of the textarea.
- Return JSON strings, not PyProxy objects. Pass input via `globals.set`, never string-interpolate user text into Python.
- No spaCy, ever. Packages must come from the Pyodide 314.0.8 list.
