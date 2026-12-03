# Installing NLTK Data

Source: https://www.nltk.org/data.html

> "NLTK comes with many corpora, toy grammars, trained models, etc. A complete list is posted at: https://www.nltk.org/nltk_data/"

## Command line (used in the Netlify build)
> "Run the command `python -m nltk.downloader all`. ... You can use the `-d` flag to specify a different location (but if you do this, be sure to set the `NLTK_DATA` environment variable accordingly)."

Project command (only what we need, not `all`):
```bash
python -m nltk.downloader -d ./nltk_data punkt_tab stopwords vader_lexicon
export NLTK_DATA=./nltk_data
```

## Manual installation (used for the browser / Pyodide)
> "Create a folder `nltk_data` ... and subfolders `chunkers`, `grammars`, `misc`, `sentiment`, `taggers`, `corpora`, `help`, `models`, `stemmers`, `tokenizers`. Download individual packages from https://www.nltk.org/nltk_data/ ... Unzip them to the appropriate subfolder. ... Set your `NLTK_DATA` environment variable to point to your top level `nltk_data` folder."

| Package | Subfolder | Needed by |
|---------|-----------|-----------|
| `punkt_tab` | `tokenizers/` | `sent_tokenize`, `word_tokenize` |
| `stopwords` | `corpora/` | `stopwords.words('english')` |
| `vader_lexicon` | `sentiment/` | `SentimentIntensityAnalyzer` (the zip is read directly: `sentiment/vader_lexicon.zip/...`) |

The package zips are hosted at `https://raw.githubusercontent.com/nltk/nltk_data/gh-pages/packages/<subfolder>/<name>.zip` (the docs give the Brown corpus example in this form).

## Searching data paths in code
Instead of an environment variable, code can append a path: `nltk.data.path.append("/nltk_data")`. In Pyodide there are no environment variables from the shell, so the browser code uses this approach (see knowledge/pyodide-engineer).
