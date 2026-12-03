# pytest

Source: https://docs.pytest.org/en/stable/getting-started.html

- Install into a virtual environment: `pip install -U pytest`. Check with `pytest --version`.
- "`pytest` will run all files of the form `test_*.py` or `*_test.py` in the current directory and its subdirectories."
- Use plain `assert`. pytest's assertion introspection reports intermediate values.
- Exceptions: `with pytest.raises(SystemExit): f()`.
- Classes: prefix with `Test`. "each test has a unique instance of the class."
- Floats: `assert (0.1 + 0.2) == pytest.approx(0.3)` ("works with scalars, lists, and NumPy arrays"). Use it for VADER compound values and collocation scores.
- Temp dirs: request the `tmp_path` fixture. "pytest creates a unique-per-test-invocation temporary directory". Use it for running `build_data.py` on a fixture sample.
- `pytest -q` gives quiet output. `pytest --fixtures` lists fixtures.

## Project test layout
```
tests/
  test_nlp_core.py        # tokenizer (C++/C#), stopwords, FreqDist, collocations, skill matching on fixed strings
  test_spacy_stage.py     # ents/noun chunks/SKILL matches on 5 hand-labeled postings
  test_schemas.py         # every site/data/*.json validates against pipeline/schemas/
  test_build_small.py     # run the pipeline on tests/fixtures/postings_50.parquet + reviews_50.parquet into tmp_path
  e2e/test_site.py        # Playwright (see playwright.md)
```
