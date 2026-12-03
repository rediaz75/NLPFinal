# Files in Pyodide and Shipping NLTK Data

Sources:
- https://pyodide.org/en/stable/usage/accessing-files.html
- https://www.nltk.org/data.html (manual installation layout)

## Downloading external archives
> "If you are using Pyodide in the browser, you should download external files and save them to the virtual file system. The recommended way to do this is to zip the files and unpack them into the file system with `pyodide.unpackArchive()`."

```js
let zipResponse = await fetch("myfiles.zip");
let zipBinary = await zipResponse.arrayBuffer();
pyodide.unpackArchive(zipBinary, "zip");
```
Alternative from Python:
```python
from pyodide.http import pyfetch
response = await pyfetch("https://some_url/myfiles.zip")
await response.unpack_archive()
```

## Project recipe for NLTK data
1. At build time, the Netlify build runs `python -m nltk.downloader -d build/nltk_data punkt_tab stopwords vader_lexicon`, then zips **only these** into `site/py/nltk_data.zip`, keeping the NLTK layout (`tokenizers/punkt_tab/...`, `corpora/stopwords/...`, `sentiment/vader_lexicon.zip`).
2. In the worker: `pyodide.unpackArchive(buf, "zip", { extractDir: "/nltk_data" })`, then in Python `import nltk; nltk.data.path.insert(0, "/nltk_data")`.
3. Also ship `site/py/nlp_core.py` and `site/py/domain_stopwords.txt`. Write them with `pyodide.FS.writeFile("/home/pyodide/nlp_core.py", text)` and import them.
4. Size budget: keep the English stopwords and the punkt_tab English model only. Trim other languages from the zip if it is over about 1 MB.

## Node.js (for QA tests)
`pyodide.mountNodeFS("my_package", "/path/to/my_package")` mounts a host folder. QA can use this with the `pyodide` npm package to test `nlp_core.py` under Pyodide in CI.
