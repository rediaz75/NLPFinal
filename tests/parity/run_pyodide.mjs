// Build <-> browser parity: run the published site/py/nlp_core.py in Pyodide 314.0.8
// under Node with the same files the browser worker loads, and print the analyze()
// output for every fixture posting as JSON on stdout.
// Docs: https://pyodide.org/en/stable/usage/accessing-files.html
// Usage: node tests/parity/run_pyodide.mjs <site_dir> <fixtures.json>
import { readFileSync } from "node:fs";
import { resolve } from "node:path";
import { loadPyodide } from "pyodide";

const [siteDir, fixturePath] = process.argv.slice(2).map((p) => resolve(p));
const py = await loadPyodide();
await py.loadPackage("nltk", { messageCallback: () => {} });
py.unpackArchive(new Uint8Array(readFileSync(`${siteDir}/py/nltk_data.zip`)), "zip", { extractDir: "/nltk_data" });
py.FS.writeFile("/home/pyodide/nlp_core.py", readFileSync(`${siteDir}/py/nlp_core.py`, "utf8"));
py.FS.writeFile("/home/pyodide/domain_stopwords.txt", readFileSync(`${siteDir}/py/domain_stopwords.txt`, "utf8"));
py.globals.set("VOCAB_JSON", readFileSync(`${siteDir}/data/skill_vocab.json`, "utf8"));
py.globals.set("FIXTURES_JSON", readFileSync(fixturePath, "utf8"));
const out = await py.runPythonAsync(`
import json, sys, nltk
nltk.data.path.insert(0, '/nltk_data')
sys.path.insert(0, '/home/pyodide')
import nlp_core
vocab = json.loads(VOCAB_JSON)['skills']
docs = json.loads(FIXTURES_JSON)
json.dumps({d['id']: nlp_core.analyze(d['text'], vocab) for d in docs}, sort_keys=True)
`);
process.stdout.write(out);
