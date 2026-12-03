"""Unit tests for the shared NLTK core (pipeline/nlp_core.py)."""

import json

import pytest
from nltk.probability import FreqDist

import nlp_core


def test_clean_strips_html_bullets_urls_emails():
    s = nlp_core.clean("<p>Use <b>SQL</b> &amp; Python</p>• Apply at https://x.io/a or hr@x.io")
    assert "<" not in s and "&amp;" not in s and "https" not in s and "@" not in s
    assert "SQL & Python" in s and "•" not in s


def test_clean_splits_run_on_sentences_but_keeps_tech_tokens():
    s = nlp_core.clean("inclusion.Who you are:You must know .NET, Node.js and the U.S. market.")
    assert "inclusion. Who you are: You must" in s
    assert ".NET" in s and "Node.js" in s and "U.S." in s


@pytest.mark.parametrize(
    "text,expected",
    [
        ("C++ and C# developer", ["c++", "and", "c#", "developer"]),
        ("We use .NET and Node.js.", ["we", "use", ".net", "and", "node.js"]),
        ("R&D at AT&T", ["r&d", "at", "at&t"]),
        ("the company's CI/CD", ["the", "company", "ci", "cd"]),
    ],
)
def test_tokenizer_keeps_tech_tokens_whole(text, expected):
    assert nlp_core.tokenize(text) == expected


def test_case_sensitive_short_skills():
    assert "R" in nlp_core.tokenize("Experience with R and Python")
    assert "R" not in nlp_core.tokenize("r is a letter")
    assert "C" in nlp_core.tokenize("C and C++")


def test_stopwords_are_stock_plus_domain():
    stop = nlp_core.load_stopwords()
    assert {"the", "and", "not"} <= stop                       # stock NLTK English
    assert {"experience", "team", "role", "required", "preferred", "equal", "employer"} <= stop
    assert "python" not in stop and "management" not in stop   # skill words stay


def test_skill_key_canonical_form():
    assert nlp_core.skill_key("CI/CD") == "ci cd"
    assert nlp_core.skill_key("Power BI") == "power bi"
    assert nlp_core.skill_key("driver's license") == "driver license"
    assert nlp_core.skill_key("R") == "R"


def test_match_skills_multiword_first():
    vocab = ["power bi", "sql", "c++", "microsoft excel", "excel", "R"]
    toks = nlp_core.tokenize(nlp_core.clean("Power BI, SQL and C++; Microsoft Excel. R is a plus."))
    hits = nlp_core.match_skills(toks, vocab)
    assert isinstance(hits, FreqDist)
    assert set(hits) == {"power bi", "sql", "c++", "microsoft excel", "R"}  # "excel" is inside the MWE


def test_analyze_finds_multiword_skills():
    out = nlp_core.analyze("Experience with Power BI, SQL and C++ required.", ["power bi", "sql", "c++"])
    assert {s["skill"] for s in out["skills"]} == {"power bi", "sql", "c++"}


def test_analyze_e2e_sample(vocab):
    text = "We need a data analyst with SQL, Python and Power BI experience and strong communication skills."
    out = nlp_core.analyze(text, vocab)
    skills = [s["skill"] for s in out["skills"]]
    assert {"sql", "python", "power bi"} <= set(skills)
    assert skills[0] == "power bi"  # multi-word skills first when counts tie
    assert out["word_count"] == len(nlp_core.tokenize(nlp_core.clean(text)))
    assert out["nltk_version"] == "3.9.4"


def test_analyze_output_contract_and_determinism(vocab):
    text = "Customer service, customer service and Excel. Excel! Communication and teamwork."
    a = nlp_core.analyze(text, vocab)
    b = nlp_core.analyze(text, vocab)
    assert json.dumps(a, sort_keys=True) == json.dumps(b, sort_keys=True)
    assert set(a) == {"skills", "top_words", "bigrams", "trigrams", "word_count", "unique_words", "nltk_version"}
    assert a["skills"][0] == {"skill": "customer service", "count": 2}
    assert all(set(w) == {"term", "count"} for w in a["top_words"])
    assert {"phrase": "customer service", "count": 2} in a["bigrams"]
    # bigrams never contain stopwords
    stop = nlp_core.load_stopwords()
    assert all(not (set(b["phrase"].split()) & stop) for b in a["bigrams"])


def test_analyze_empty_text(vocab):
    out = nlp_core.analyze("", vocab)
    assert out["skills"] == [] and out["word_count"] == 0


def test_nlp_core_imports_only_stdlib_and_nltk():
    import ast
    import sys
    from pathlib import Path

    tree = ast.parse(Path(nlp_core.__file__).read_text())
    mods = {n.names[0].name.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.Import)}
    mods |= {n.module.split(".")[0] for n in ast.walk(tree) if isinstance(n, ast.ImportFrom) and n.module}
    allowed = set(sys.stdlib_module_names) | {"nltk", "__future__"}
    assert mods <= allowed, mods - allowed
