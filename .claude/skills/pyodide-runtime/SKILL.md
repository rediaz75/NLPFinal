---
name: pyodide-runtime
description: "Load Pyodide 314.0.8 from the jsDelivr CDN in a module Web Worker, load nltk, unpack nltk_data.zip, run nlp_core.analyze(text, skill_vocab) for the 'Find Skills for Job Posting' feature and return JSON to the page. Use for any browser-side Python work."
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
  const vocab = await (await fetch("/data/skill_vocab.json")).text();
  py.globals.set("VOCAB_JSON", vocab);
  py.FS.writeFile("/home/pyodide/nlp_core.py", await (await fetch("/py/nlp_core.py")).text());
  await py.runPythonAsync("import json, nltk; nltk.data.path.insert(0,'/nltk_data'); import nlp_core; VOCAB = json.loads(VOCAB_JSON)['skills']");
  return py;
})();
self.onmessage = async ({ data: { id, text } }) => {
  try { const py = await ready; py.globals.set("text", text);
    self.postMessage({ id, result: await py.runPythonAsync("json.dumps(nlp_core.analyze(text, VOCAB))") });
  } catch (e) { self.postMessage({ id, error: String(e) }); }
};
```
- Input is **pasted job-description text only**. Never fetch URLs (CORS + job sites block scraping); if the text starts with `http`, ask the user to paste the description instead.
- Lazy-load: create the worker on first click or first focus of the textarea.
- Return JSON strings, not PyProxy objects. Pass input via `globals.set`, never string-interpolate user text into Python.
- No spaCy, ever. Packages must come from the Pyodide 314.0.8 list.
