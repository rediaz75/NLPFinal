# NLTK Stopwords

Source: NLTK Book, Chapter 2 "Accessing Text Corpora and Lexical Resources", section on the stopwords corpus. https://www.nltk.org/book/ch02.html

> "There is also a corpus of stopwords, that is, high-frequency words like *the*, *to* and *also* that we sometimes want to filter out of a document before further processing. Stopwords usually have little lexical content, and their presence in a text fails to distinguish it from other texts."

```python
>>> from nltk.corpus import stopwords
>>> stopwords.words('english')
['i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves', 'you', 'your', ...]
```

The book's content-fraction example:

```python
>>> def content_fraction(text):
...     stopwords = nltk.corpus.stopwords.words('english')
...     content = [w for w in text if w.lower() not in stopwords]
...     return len(content) / len(text)
>>> content_fraction(nltk.corpus.reuters.words())
0.7364374824583169
```
"Thus, with the help of stopwords we filter out over a quarter of the words of the text."

## Notes for this project
- `stopwords.words('english')` returns a **list**. Convert it to a `set` once for fast lookups.
- Lowercase tokens before checking (`w.lower() not in STOP`), as the book does.
- The list contains negations such as `not`, `no`, `nor`, `don`, `shouldn`. **Do not remove stopwords before VADER**: VADER needs negations (see [vader.md](vader.md)). Remove them only for frequency and collocation counts.
- Add a **domain stoplist** for review text, for example "company", "work", "working", "job", "employee", "people", "place", "lot", "get", "good"/"great" (for skill counts only). Keep it in `pipeline/domain_stopwords.txt` so that the build and the browser share it.
- Data package: `stopwords` (see [data-downloads.md](data-downloads.md)).
