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
- Add a **domain stoplist** for job postings (docs/01-nltk.md §1.2), for example "experience", "work", "team", "job", "role", "opportunity", "company", "including", "ability", "strong", "years", "required", "preferred", "position", "candidate", "equal", "employer", "benefits" and "status". Build it from words in more than about 50% of postings, then review it by hand. Keep it in `pipeline/domain_stopwords.txt` so that the build and the browser share it.
- Data package: `stopwords` (see [data-downloads.md](data-downloads.md)).
