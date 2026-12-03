"""Tests for the NLTK build stage (pipeline/nltk_stage.py)."""

import pandas as pd
import pytest
from nltk.collocations import BigramCollocationFinder, TrigramCollocationFinder
from nltk.metrics import BigramAssocMeasures, TrigramAssocMeasures

import nlp_core
import nltk_stage

DOCS = [
    "Machine learning and project management. Machine learning with Python.",
    "Project management, customer service and machine learning experience.",
    "Customer service skills; customer service focus; project management.",
]


@pytest.fixture(scope="module")
def docs():
    return nltk_stage.tokenize_corpus(DOCS)


@pytest.fixture(scope="module")
def seg_docs():
    return nltk_stage.segment_corpus(DOCS)


def test_flattened_segments_equal_tokenize():
    import nlp_core as nc

    for d in DOCS + ["<li>C++</li><li>.NET</li>\u2022 Node.js. U.S. market; R&D: AT&T"]:
        assert [t for seg in nc.segments(nc.clean(d)) for t in seg] == nc.tokenize(nc.clean(d))


def test_top_words_doc_freq(docs):
    out = nltk_stage.top_words(docs, nlp_core.load_stopwords())
    rows = {r["term"]: r for r in out["all"]}
    assert out["library"] == "nltk"
    assert rows["management"]["doc_freq"] == 1.0  # in all 3 postings
    assert rows["learning"]["count"] == 3 and rows["learning"]["doc_freq"] == pytest.approx(2 / 3, abs=1e-4)
    assert "experience" not in rows  # domain stopword


def test_finders_match_from_documents_with_word_filter(seg_docs):
    """The memory-saving finders give the same scores as from_documents + word filter."""
    stop = nlp_core.load_stopwords()
    segs = [seg for segs in seg_docs for seg in segs]
    bf, tf = nltk_stage.build_finders(segs, stop)
    ref_b = BigramCollocationFinder.from_documents(segs)
    ref_t = TrigramCollocationFinder.from_documents(segs)
    for ref in (ref_b, ref_t):
        ref.apply_word_filter(lambda w: not nlp_core.is_content(w, stop))
    assert dict(bf.score_ngrams(BigramAssocMeasures.likelihood_ratio)) == pytest.approx(
        dict(ref_b.score_ngrams(BigramAssocMeasures.likelihood_ratio)))
    assert dict(tf.score_ngrams(TrigramAssocMeasures.pmi)) == pytest.approx(
        dict(ref_t.score_ngrams(TrigramAssocMeasures.pmi)))


def test_collocations_never_cross_postings_bullets_or_sentences():
    seg_docs = nltk_stage.segment_corpus(["alpha beta", "gamma delta", "\u2022 kilo lima\u2022 mike november. oscar papa"] * 3)
    out = nltk_stage.collocations(seg_docs, nlp_core.load_stopwords(), min_freq=1)
    phrases = {b["phrase"] for b in out["bigrams"]}
    assert "alpha beta" in phrases and "kilo lima" in phrases
    assert not phrases & {"beta gamma", "lima mike", "november oscar"}


def test_collocations_shape(seg_docs):
    out = nltk_stage.collocations(seg_docs, nlp_core.load_stopwords(), min_freq=2)
    top = out["bigrams"][0]
    assert set(top) == {"phrase", "freq", "llr", "pmi"}
    assert {b["phrase"] for b in out["bigrams"]} >= {"machine learning", "project management", "customer service"}
    llrs = [b["llr"] for b in out["bigrams"]]
    assert llrs == sorted(llrs, reverse=True)


def test_skills_nltk_doc_freq(docs):
    sets = nltk_stage.skill_sets(docs, ["machine learning", "project management", "customer service", "python"])
    out = nltk_stage.skills_nltk(sets)
    rows = {r["skill"]: r for r in out["skills"]}
    assert rows["project management"]["postings"] == 3 and rows["project management"]["share"] == 1.0
    assert rows["python"]["postings"] == 1


def _reviews():
    return pd.DataFrame({
        "company_key": ["acme"] * 30 + ["other"] * 2,
        "firm": ["Acme"] * 30 + ["Other"] * 2,
        "overall_rating": [5] * 15 + [1] * 15 + [3, 3],
        "matched": [True] * 30 + [False] * 2,
        "headline": ["Great place"] * 15 + ["Terrible management"] * 15 + ["ok", "ok"],
        "pros": ["Great people and good pay"] * 15 + ["Nothing"] * 15 + ["", ""],
        "cons": ["Long hours"] * 15 + ["Awful pay, bad managers, no growth"] * 15 + ["meh", "meh"],
    })


def test_vader_on_reviews_and_aggregates():
    scored = nltk_stage.score_reviews(_reviews())
    assert scored.loc[0, "pros"] > 0 > scored.loc[20, "cons"]
    out = nltk_stage.sentiment(scored, {"acme": "Acme Corp"}, min_reviews=30)
    assert out["library"] == "nltk"
    assert [c["company"] for c in out["by_company"]] == ["Acme Corp"]
    by_rating = {r["rating"]: r["mean_compound"] for r in out["by_rating"]}
    assert by_rating[5] > by_rating[1]
    assert out["join"]["companies_with_min_reviews"] == 1


def test_vader_min_reviews_threshold():
    scored = nltk_stage.score_reviews(_reviews())
    out = nltk_stage.sentiment(scored, {"acme": "Acme"}, min_reviews=31)
    assert out["by_company"] == []
