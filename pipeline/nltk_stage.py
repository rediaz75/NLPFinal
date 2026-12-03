"""NLTK build stage: word counts, collocations, skill document frequency, VADER.

Sources:
- FreqDist: https://www.nltk.org/api/nltk.probability.FreqDist.html
- Collocations HOWTO (finders built from FreqDists, filters, PMI, likelihood ratio):
  https://www.nltk.org/howto/collocations.html
- VADER: https://www.nltk.org/api/nltk.sentiment.vader.html
  Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for
  Sentiment Analysis of Social Media Text. ICWSM-14.
"""

from __future__ import annotations

import logging
from collections.abc import Iterable

import pandas as pd
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.metrics import BigramAssocMeasures, TrigramAssocMeasures
from nltk.probability import FreqDist

import nlp_core

log = logging.getLogger(__name__)
POS, NEG = 0.05, -0.05  # VADER authors' compound thresholds


def r4(x: float) -> float:
    return round(float(x), 4)


def segment_corpus(texts: Iterable[str]) -> list[list[list[str]]]:
    """Clean + tokenize every description into line/sentence segments (nlp_core)."""
    return [nlp_core.segments(nlp_core.clean(t)) for t in texts]


def flatten(seg_docs: list[list[list[str]]]) -> list[list[str]]:
    """One token list per posting (equal to nlp_core.tokenize of the cleaned text)."""
    return [[t for seg in segs for t in seg] for segs in seg_docs]


def tokenize_corpus(texts: Iterable[str]) -> list[list[str]]:
    return flatten(segment_corpus(texts))


# ---------------------------------------------------------------------------
# Words
# ---------------------------------------------------------------------------
def top_words(docs: list[list[str]], stop: frozenset[str], n: int = 200) -> dict:
    counts, doc_freq = FreqDist(), FreqDist()
    for toks in docs:
        content = [t for t in toks if nlp_core.is_content(t, stop)]
        counts.update(content)
        doc_freq.update(set(content))
    n_docs = max(len(docs), 1)
    top = sorted(counts.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return {
        "library": "nltk",
        "n_postings": len(docs),
        "total_tokens": sum(len(d) for d in docs),
        "all": [{"term": t, "count": c, "doc_freq": r4(doc_freq[t] / n_docs)} for t, c in top],
    }


# ---------------------------------------------------------------------------
# Collocations
# ---------------------------------------------------------------------------
def build_finders(segs: Iterable[list[str]], stop: frozenset[str]):
    """Bigram and trigram finders over segments (lines/sentences of postings).

    N-grams never span two postings, two bullets or two sentences.

    Equivalent to ``from_documents(docs)`` + ``apply_word_filter(stopword)``, but
    only n-grams of content words are stored, which keeps memory small on the
    Netlify build machine. Marginals (word_fd, and the wildcard counts) still use
    every token, exactly as from_documents does.
    """
    word_fd, bigram_fd, wildcard_fd, trigram_fd = FreqDist(), FreqDist(), FreqDist(), FreqDist()
    for toks in segs:
        word_fd.update(toks)
        ok = [nlp_core.is_content(t, stop) for t in toks]
        for i in range(len(toks) - 1):
            if ok[i] and ok[i + 1]:
                bigram_fd[(toks[i], toks[i + 1])] += 1
            if i + 2 < len(toks) and ok[i] and ok[i + 2]:
                wildcard_fd[(toks[i], toks[i + 2])] += 1
                if ok[i + 1]:
                    trigram_fd[(toks[i], toks[i + 1], toks[i + 2])] += 1
    bigrams = BigramCollocationFinder(word_fd, bigram_fd)
    trigrams = TrigramCollocationFinder(word_fd, bigram_fd, wildcard_fd, trigram_fd)
    return bigrams, trigrams


def _rows(finder, measures, ranked: list[tuple]) -> list[dict]:
    pmi = dict(finder.score_ngrams(measures.pmi))
    return [
        {"phrase": " ".join(g), "freq": int(finder.ngram_fd[g]), "llr": r4(s), "pmi": r4(pmi[g])}
        for g, s in ranked
    ]


def collocations(seg_docs: list[list[list[str]]], stop: frozenset[str], n: int = 100, min_freq: int | None = None) -> dict:
    """Top bigrams by log-likelihood ratio (default) and trigrams by frequency; PMI as a second view."""
    min_freq = min_freq or max(3, len(seg_docs) // 1000)
    bf, tf = build_finders((seg for segs in seg_docs for seg in segs), stop)
    bf.apply_freq_filter(min_freq)
    tf.apply_freq_filter(min_freq)
    out = {
        "library": "nltk", "n_postings": len(seg_docs), "min_freq": min_freq,
        "ranking": {"bigrams": "llr", "trigrams": "freq"},
        "ranking_note": "Trigram LLR is dominated by any strong pair inside the trigram "
                        "(every 'X customer service' scores ~the same), so trigrams are ranked by frequency.",
    }
    for key, finder, m in (("bigrams", bf, BigramAssocMeasures), ("trigrams", tf, TrigramAssocMeasures)):
        llr = finder.score_ngrams(m.likelihood_ratio)
        pmi = finder.score_ngrams(m.pmi)
        if key == "trigrams":
            llr_d = dict(llr)
            llr = sorted(llr, key=lambda gs: (-finder.ngram_fd[gs[0]], -llr_d[gs[0]], gs[0]))
        out[key] = _rows(finder, m, llr[:n])
        out[f"{key}_by_pmi"] = _rows(finder, m, [(g, s) for g, s in pmi[: n // 2]])
        out[f"{key}_candidates"] = len(llr)
    return out


# ---------------------------------------------------------------------------
# Skills (frequency-based view, MWETokenizer over the full NLTK sample)
# ---------------------------------------------------------------------------
def skill_sets(docs: list[list[str]], vocab: list[str]) -> list[set[str]]:
    return [set(nlp_core.match_skills(toks, vocab)) for toks in docs]


def skills_nltk(sets: list[set[str]], n: int = 200) -> dict:
    df = FreqDist(s for st in sets for s in st)
    n_docs = max(len(sets), 1)
    top = sorted(df.items(), key=lambda kv: (-kv[1], kv[0]))[:n]
    return {
        "library": "nltk",
        "method": "MWETokenizer dictionary match (frequency-based)",
        "n_postings": len(sets),
        "skills": [{"skill": s, "postings": c, "share": r4(c / n_docs)} for s, c in top],
    }


# ---------------------------------------------------------------------------
# VADER on Glassdoor reviews (never on postings)
# ---------------------------------------------------------------------------
def score_reviews(reviews: pd.DataFrame) -> pd.DataFrame:
    from nltk.sentiment import SentimentIntensityAnalyzer

    sia = SentimentIntensityAnalyzer()
    out = reviews[["company_key", "firm", "overall_rating", "matched"]].copy()
    for col in ("headline", "pros", "cons"):
        out[col] = [sia.polarity_scores(t)["compound"] if t else 0.0 for t in reviews[col]]
    joined = (reviews["headline"] + ". " + reviews["pros"] + ". " + reviews["cons"]).str.strip(". ")
    out["compound"] = [sia.polarity_scores(t)["compound"] for t in joined]
    return out


def _summary(c: pd.Series) -> dict:
    return {
        "mean_compound": r4(c.mean()),
        "pos_share": r4((c >= POS).mean()),
        "neg_share": r4((c <= NEG).mean()),
        "n": int(len(c)),
    }


def sentiment(scored: pd.DataFrame, company_names: dict[str, str], min_reviews: int = 30) -> dict:
    by_rating = [
        {"rating": int(r), "mean_compound": r4(g["compound"].mean()), "n": int(len(g))}
        for r, g in scored.groupby("overall_rating", sort=True)
    ]
    matched = scored[scored["matched"]]
    by_company = []
    for key, g in matched.groupby("company_key", sort=True):
        if len(g) >= min_reviews:
            by_company.append({"company": company_names.get(key, key), **_summary(g["compound"])})
    by_company.sort(key=lambda d: (-d["mean_compound"], d["company"]))
    return {
        "library": "nltk",
        "method": "VADER compound on headline + pros + cons (Glassdoor reviews only)",
        "overall": _summary(scored["compound"]),
        "by_field": {f: r4(scored[f].mean()) for f in ("headline", "pros", "cons")},
        "by_rating": by_rating,
        "by_company": by_company,
        "min_reviews": min_reviews,
        "join": {
            "posting_companies": len(company_names),
            "companies_with_reviews": int(matched["company_key"].nunique()),
            "companies_with_min_reviews": len(by_company),
            "matched_reviews": int(len(matched)),
        },
    }
