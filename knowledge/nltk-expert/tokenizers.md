# NLTK Tokenizers

Source: https://www.nltk.org/api/nltk.tokenize.html (package index and examples)

## Sentence and word tokenizing (Punkt + Treebank)
From the `nltk.tokenize` package docs:

```python
>>> from nltk.tokenize import sent_tokenize, word_tokenize
>>> s = "Good muffins cost $3.88\nin New York.  Please buy me\ntwo of them.\n\nThanks."
>>> sent_tokenize(s)
['Good muffins cost $3.88\nin New York.', 'Please buy me\ntwo of them.', 'Thanks.']
>>> [word_tokenize(t) for t in sent_tokenize(s)]
[['Good', 'muffins', 'cost', '$', '3.88', 'in', 'New', 'York', '.'],
 ['Please', 'buy', 'me', 'two', 'of', 'them', '.'], ['Thanks', '.']]
```

- `sent_tokenize` uses the pre-trained **Punkt** model. It needs the `punkt_tab` data package (see [data-downloads.md](data-downloads.md)).
- `word_tokenize` is the recommended word tokenizer. It splits sentences first, then applies a Treebank-style word tokenizer, so punctuation and `$` become separate tokens.
- The docs caution: when tokenizing a Unicode string, make sure you are not using an encoded (bytes) version of it.

## Other tokenizers in `nltk.tokenize` (all listed in the package index)
| Tokenizer | Module page | Use in this project |
|-----------|-------------|---------------------|
| `RegexpTokenizer(pattern)` | https://www.nltk.org/api/nltk.tokenize.regexp.html | **Default for skill and keyword counting.** A pattern like `r"[A-Za-z][A-Za-z+#.\-]*"` keeps `C++`, `C#`, `.NET` and `node.js` whole. Pure Python, so it runs identically in Pyodide. |
| `wordpunct_tokenize(text)` | https://www.nltk.org/api/nltk.tokenize.regexp.html | Splits on `\w+|[^\w\s]+`. The collocations HOWTO uses it in examples. |
| `MWETokenizer(mwes, separator='_')` with `.add_mwe()` | https://www.nltk.org/api/nltk.tokenize.mwe.html | Merges known multi-word expressions (for example `('machine', 'learning')` becomes `machine_learning`) after word tokenizing. |
| `TweetTokenizer` | https://www.nltk.org/api/nltk.tokenize.casual.html | Handles emoticons, hashtags and repeated characters. Not needed for job postings. |
| Punkt classes (`PunktSentenceTokenizer`, `PunktParameters`) | https://www.nltk.org/api/nltk.tokenize.punkt.html | The model behind `sent_tokenize`. |

## Project rules
- The **same tokenizer function** must be used at build time and in the browser (skill `build-browser-parity`). Put it in `pipeline/nlp_core.py`.
- Clean HTML, bullets and URLs *before* tokenizing (skill `text-normalization`).
- **Skill matching in the browser** ("Find Skills for Job Posting"): lowercase the `RegexpTokenizer` tokens, then run an `MWETokenizer` loaded with every multi-word skill from `skill_vocab.json` (`tuple(s.split())`). Any merged token or single token in the vocabulary is a skill hit. No NLTK data files are needed.
