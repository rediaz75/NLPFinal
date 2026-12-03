// Module Web Worker: runs NLTK 3.9.4 in Pyodide 314.0.8 for "Find Skills for Job Posting".
// Docs: https://pyodide.org/en/stable/usage/webworker.html (module worker required),
//       https://pyodide.org/en/stable/usage/accessing-files.html (unpackArchive).
// The pasted text never leaves the browser; this worker fetches only our own static
// files and the pinned Pyodide/nltk packages from the jsDelivr CDN. It never fetches URLs
// supplied by the user. spaCy is not available in Pyodide and is never loaded here.
import { loadPyodide } from "https://cdn.jsdelivr.net/pyodide/v314.0.8/full/pyodide.mjs";

const BASE = new URL("./", import.meta.url); // site root, works on any deploy path
const MAX_CHARS = 20000; // same limit as the textarea; a script cannot bypass it here

function status(message) {
  self.postMessage({ type: "status", message });
}

async function fetchOk(path, kind) {
  const res = await fetch(new URL(path, BASE));
  if (!res.ok) throw new Error(`Could not load ${path} (${res.status})`);
  return kind === "text" ? res.text() : res.arrayBuffer();
}

const ready = (async () => {
  status("Loading Python…");
  const py = await loadPyodide();
  status("Loading NLTK…");
  await py.loadPackage("nltk");
  const [zip, vocab, core, stop] = await Promise.all([
    fetchOk("py/nltk_data.zip", "binary"),
    fetchOk("data/skill_vocab.json", "text"),
    fetchOk("py/nlp_core.py", "text"),
    fetchOk("py/domain_stopwords.txt", "text"),
  ]);
  py.unpackArchive(zip, "zip", { extractDir: "/nltk_data" });
  py.FS.writeFile("/home/pyodide/nlp_core.py", core);
  py.FS.writeFile("/home/pyodide/domain_stopwords.txt", stop);
  py.globals.set("VOCAB_JSON", vocab);
  await py.runPythonAsync(
    "import json, sys, nltk\n" +
      "nltk.data.path.insert(0, '/nltk_data')\n" +
      "sys.path.insert(0, '/home/pyodide')\n" +
      "import nlp_core\n" +
      "VOCAB = json.loads(VOCAB_JSON)['skills']\n" +
      "nlp_core.load_stopwords()\n",
  );
  status("Ready");
  return py;
})();
ready.catch(() => {}); // errors are reported per request below

const message = (err) => String(err && err.message ? err.message : err);

self.onmessage = async (event) => {
  const { id, text } = event.data;
  let py;
  try {
    py = await ready;
  } catch (err) {
    // Loading failed (for example the CDN was unreachable): the page starts a new worker.
    self.postMessage({ type: "result", id, error: message(err), initError: true });
    return;
  }
  try {
    // Pass user text through globals, never by string interpolation into Python.
    py.globals.set("TEXT", String(text).slice(0, MAX_CHARS));
    const result = await py.runPythonAsync("json.dumps(nlp_core.analyze(TEXT, VOCAB))");
    self.postMessage({ type: "result", id, result });
  } catch (err) {
    self.postMessage({ type: "result", id, error: message(err) });
  } finally {
    if (py.globals.has("TEXT")) py.globals.delete("TEXT");
  }
};
