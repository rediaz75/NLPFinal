"""End-to-end build on the 50-row posting and review fixtures (offline, small)."""

import json
from pathlib import Path

import jsonschema

import build_data

ROOT = Path(__file__).resolve().parent.parent
FIX = ROOT / "tests" / "fixtures"
SCHEMAS = ROOT / "pipeline" / "schemas"


def test_build_small(tmp_path):
    out = tmp_path / "data"
    rc = build_data.main([
        "--postings", str(FIX / "postings_50.parquet"),
        "--reviews-file", str(FIX / "reviews_50.parquet"),
        "--sample", "50", "--spacy-sample", "20", "--reviews", "50",
        "--out", str(out),
    ])
    assert rc == 0
    names = {p.stem for p in out.glob("*.json")}
    assert names == {p.name.removesuffix(".schema.json") for p in SCHEMAS.glob("*.schema.json")}
    for name in names:
        schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text())
        jsonschema.validate(json.loads((out / f"{name}.json").read_text()), schema)
    meta = json.loads((out / "meta.json").read_text())
    assert meta["samples"]["nltk_postings"] == 50 and meta["samples"]["spacy_postings"] == 20
    assert {"load", "nltk_collocations", "vader_reviews", "spacy", "total"} <= set(meta["timings"])
    sent = json.loads((out / "sentiment.json").read_text())
    assert sent["join"]["companies_with_min_reviews"] == 1  # the fixture's matched company (35 reviews)
    assert (tmp_path / "py" / "nlp_core.py").read_text() == (ROOT / "pipeline" / "nlp_core.py").read_text()
