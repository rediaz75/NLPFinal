"""Shared NLTK core for the build and the browser (Pyodide).

This file is the single source. The build copies it to ``site/py/nlp_core.py``;
never edit the copy. It imports only the standard library and nltk, so the same
code runs in CPython 3.12 (Netlify build) and in Pyodide 314.0.8 (browser).

Sources:
- RegexpTokenizer / MWETokenizer: https://www.nltk.org/api/nltk.tokenize.html
- Stopwords corpus: https://www.nltk.org/book/ch02.html
- FreqDist: https://www.nltk.org/api/nltk.probability.FreqDist.html
- Collocations: https://www.nltk.org/howto/collocations.html
"""

from __future__ import annotations

import html
import re
import unicodedata
from pathlib import Path

import nltk
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.probability import FreqDist
from nltk.tokenize import MWETokenizer, RegexpTokenizer

__all__ = [
    "CASE_SENSITIVE_SKILLS",
    "analyze",
    "clean",
    "content_tokens",
    "load_stopwords",
    "match_skills",
    "skill_key",
    "tokenize",
]

# ---------------------------------------------------------------------------
# Cleaning (text-normalization skill): keep case and punctuation for spaCy.
# ---------------------------------------------------------------------------
_TAG = re.compile(r"<[^>]+>")
_URL_EMAIL = re.compile(r"https?://\S+|www\.\S+|\S+@\S+\.\S+")
_BULLETS = re.compile(r"[•·▪●◦‣⁃∙]")
# "inclusion.Who you are:You must" -> "inclusion. Who you are: You must".
# Only lowercase-letter + punctuation + Capital + lowercase, so U.S., .NET and
# Node.js are untouched.
_RUN_ON = re.compile(r"(?<=[a-z])([.:;!?])(?=[A-Z][a-z])")
_SPACES = re.compile(r"[ \t\r\f\v]+")
_NEWLINES = re.compile(r"\s*\n\s*")


def clean(text: str) -> str:
    """Normalize unicode, strip HTML remnants, bullets, URLs and e-mails."""
    if not text:
        return ""
    s = unicodedata.normalize("NFKC", str(text))
    s = html.unescape(s)
    s = _TAG.sub(" ", s)
    s = _URL_EMAIL.sub(" ", s)
    s = _BULLETS.sub(" ", s)
    s = _RUN_ON.sub(r"\1 ", s)
    s = _SPACES.sub(" ", s)
    s = _NEWLINES.sub("\n", s)
    return s.strip()


# ---------------------------------------------------------------------------
# Tokenizing: keeps C++, C#, .NET, Node.js, R&D and AT&T whole.
# ---------------------------------------------------------------------------
TOKEN_PATTERN = r"(?<![A-Za-z0-9])\.[A-Za-z][A-Za-z0-9]*|[A-Za-z][A-Za-z0-9+#.&\-']*"
_TOKENIZER = RegexpTokenizer(TOKEN_PATTERN)
_TRAIL = ".-'&"

# Short skills that are only skills in this exact case ("R", "C").
# Matched on the original form (like spaCy ORTH), never lowercased.
CASE_SENSITIVE_SKILLS = frozenset({"R", "C"})


def _norm_token(tok: str) -> str:
    t = tok.rstrip(_TRAIL)
    if t.lower().endswith("'s"):
        t = t[:-2]
    if t in CASE_SENSITIVE_SKILLS:
        return t
    return t.lower()


def tokenize(text: str) -> list[str]:
    """Tokenize text with the shared RegexpTokenizer and normalize case.

    Tokens are lowercased, except the case-sensitive short skills ("R", "C").
    """
    out = []
    for tok in _TOKENIZER.tokenize(text):
        t = _norm_token(tok)
        if t:
            out.append(t)
    return out


# ---------------------------------------------------------------------------
# Stopwords: stock English list + the job-posting domain list.
# ---------------------------------------------------------------------------
_STOP_CACHE: dict[str, frozenset[str]] = {}


def _domain_stopwords_path() -> Path:
    return Path(__file__).with_name("domain_stopwords.txt")


def load_stopwords() -> frozenset[str]:
    """Return NLTK English stopwords plus ``domain_stopwords.txt`` (cached)."""
    if "all" not in _STOP_CACHE:
        from nltk.corpus import stopwords

        stock = {w.lower() for w in stopwords.words("english")}
        domain: set[str] = set()
        path = _domain_stopwords_path()
        if path.exists():
            for line in path.read_text(encoding="utf-8").splitlines():
                line = line.strip().lower()
                if line and not line.startswith("#"):
                    domain.add(line)
        _STOP_CACHE["stock"] = frozenset(stock)
        _STOP_CACHE["all"] = frozenset(stock | domain)
    return _STOP_CACHE["all"]


def is_content(tok: str, stop: frozenset[str]) -> bool:
    """A content word: not a stopword, at least 2 characters, has a letter."""
    return len(tok) > 1 and tok.lower() not in stop


def content_tokens(tokens: list[str], stop: frozenset[str] | None = None) -> list[str]:
    stop = load_stopwords() if stop is None else stop
    return [t for t in tokens if is_content(t, stop)]


# ---------------------------------------------------------------------------
# Skill matching (MWETokenizer against skill_vocab.json)
# ---------------------------------------------------------------------------
def skill_key(skill: str) -> str:
    """Canonical token form of a vocabulary entry, e.g. 'CI/CD' -> 'ci cd'."""
    return " ".join(tokenize(skill))


_MATCHER_CACHE: dict[tuple, tuple[MWETokenizer, dict[str, str]]] = {}


def _matcher(vocab: list[str]) -> tuple[MWETokenizer, dict[str, str]]:
    key = tuple(vocab)
    if key not in _MATCHER_CACHE:
        lookup: dict[str, str] = {}
        mwes = []
        for skill in vocab:
            k = skill_key(skill)
            if not k:
                continue
            lookup.setdefault(k, skill)
            parts = tuple(k.split(" "))
            if len(parts) > 1:
                mwes.append(parts)
        _MATCHER_CACHE.clear()
        _MATCHER_CACHE[key] = (MWETokenizer(mwes, separator=" "), lookup)
    return _MATCHER_CACHE[key]


def match_skills(tokens: list[str], vocab: list[str]) -> FreqDist:
    """Count vocabulary skills in a token list (multi-word skills merged first)."""
    mwe, lookup = _matcher(vocab)
    merged = mwe.tokenize(tokens)
    return FreqDist(lookup[t] for t in merged if t in lookup)


# ---------------------------------------------------------------------------
# Browser entry point: "Find Skills for Job Posting"
# ---------------------------------------------------------------------------
def _ngram_counts(tokens: list[str], stop: frozenset[str], n: int, top: int) -> list[dict]:
    if n == 2:
        finder = BigramCollocationFinder.from_words(tokens)
    else:
        finder = TrigramCollocationFinder.from_words(tokens)
    finder.apply_word_filter(lambda w: not is_content(w, stop))
    items = sorted(finder.ngram_fd.items(), key=lambda kv: (-kv[1], kv[0]))
    return [{"phrase": " ".join(g), "count": c} for g, c in items[:top]]


def analyze(text: str, skill_vocab: list[str], top: int = 15) -> dict:
    """Analyze one pasted job description with NLTK only.

    Returns skills found, top words, top bigrams and trigrams and a word count.
    Output is plain JSON-serializable data and is identical in CPython and Pyodide.
    """
    cleaned = clean(text)
    tokens = tokenize(cleaned)
    stop = load_stopwords()
    skills = match_skills(tokens, skill_vocab)
    words = FreqDist(t for t in tokens if is_content(t, stop))
    return {
        "skills": [
            {"skill": s, "count": c}
            for s, c in sorted(skills.items(), key=lambda kv: (-kv[1], -len(kv[0].split()), kv[0]))
        ],
        "top_words": [
            {"term": t, "count": c}
            for t, c in sorted(words.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
        ],
        "bigrams": _ngram_counts(tokens, stop, 2, top),
        "trigrams": _ngram_counts(tokens, stop, 3, top),
        "word_count": len(tokens),
        "unique_words": len(set(tokens)),
        "nltk_version": nltk.__version__,
    }
