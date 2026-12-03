---
name: pytest-testing
description: "Write and run pytest unit and integration tests for nlp_core, NLTK and spaCy stages, JSON schemas and a small end-to-end build. Use when adding tests or verifying pipeline changes."
---
# pytest Testing

Read first: `../../../knowledge/qa-evaluator/pytest.md`.

- Layout: `tests/test_nlp_core.py`, `test_spacy_stage.py`, `test_schemas.py`, `test_build_small.py`; fixtures in `tests/fixtures/` (50-row Parquet, parity reviews).
- Floats: `pytest.approx(x, abs=1e-4)`. Temp output: `tmp_path`.
- Example:
```python
def test_finds_multiword_skills():
    out = nlp_core.analyze("Experience with Power BI, SQL and C++ required.", ["power bi", "sql", "c++"])
    assert {s["skill"] for s in out["skills"]} == {"power bi", "sql", "c++"}
def test_build_small(tmp_path):
    build_data.main(["--postings","tests/fixtures/postings_50.parquet","--reviews","tests/fixtures/reviews_50.parquet","--out",str(tmp_path)])
    assert (tmp_path/"skills.json").exists()
```
- Mark slow spaCy tests `@pytest.mark.slow`; run `pytest -q -m "not slow"` locally, everything in CI.
