"""Build <-> browser parity: nlp_core.analyze gives identical JSON in CPython and Pyodide."""

import json
import math
import os
import shutil
import subprocess
import zipfile
from pathlib import Path

import pytest

import nlp_core

ROOT = Path(__file__).resolve().parent.parent
SITE = ROOT / "site"
FIX = ROOT / "tests" / "fixtures" / "parity_postings.json"
RUNNER = ROOT / "tests" / "parity" / "run_pyodide.mjs"


def test_site_copy_is_identical_to_source():
    assert (SITE / "py" / "nlp_core.py").read_bytes() == (ROOT / "pipeline" / "nlp_core.py").read_bytes()
    assert (SITE / "py" / "domain_stopwords.txt").read_bytes() == (ROOT / "pipeline" / "domain_stopwords.txt").read_bytes()


def test_browser_zip_has_only_english_stopwords():
    with zipfile.ZipFile(SITE / "py" / "nltk_data.zip") as zf:
        assert zf.namelist() == ["corpora/stopwords/english"]
        from nltk.corpus import stopwords

        words = zf.read("corpora/stopwords/english").decode().split()
        assert words == stopwords.words("english")


def test_requirements_pin_matches_pyodide():
    req = (ROOT / "requirements.txt").read_text()
    assert "nltk==3.9.4" in req
    assert "pyodide/v314.0.8/" in (SITE / "worker.mjs").read_text()


def _close(a, b):
    if isinstance(a, float) or isinstance(b, float):
        return math.isclose(a, b, abs_tol=1e-9)
    if isinstance(a, dict):
        return a.keys() == b.keys() and all(_close(a[k], b[k]) for k in a)
    if isinstance(a, list):
        return len(a) == len(b) and all(_close(x, y) for x, y in zip(a, b))
    return a == b


EXPECTED = ROOT / "tests" / "fixtures" / "parity_expected.json"


def test_cpython_matches_expected_outputs(vocab):
    """Fast half of the parity check: CPython output equals the committed expected JSON."""
    expected = json.loads(EXPECTED.read_text())
    build = {d["id"]: nlp_core.analyze(d["text"], vocab) for d in json.loads(FIX.read_text())}
    assert build.keys() == expected.keys()
    for k in build:
        assert _close(build[k], expected[k]), f"{k}: re-run tests/parity/make_expected.py if this change is intended"


def test_site_vocab_matches_pipeline_vocab(vocab):
    assert json.loads((SITE / "data" / "skill_vocab.json").read_text())["skills"] == vocab


@pytest.mark.slow
def test_pyodide_matches_expected_outputs():
    """Slow half: the browser runtime (Pyodide 314.0.8 under Node) gives the same JSON."""
    if not shutil.which("node") or not (RUNNER.parent / "node_modules" / "pyodide").exists():
        if os.environ.get("CI"):
            pytest.fail("parity needs node and `npm install` in tests/parity")
        pytest.skip("needs node and `npm install` in tests/parity")
    env = {**os.environ, "NODE_USE_ENV_PROXY": "1"}
    proc = subprocess.run(["node", str(RUNNER), str(SITE), str(FIX)], capture_output=True, text=True,
                          timeout=600, env=env)
    assert proc.returncode == 0, proc.stderr[-2000:]
    browser = json.loads(proc.stdout)
    expected = json.loads(EXPECTED.read_text())
    assert browser.keys() == expected.keys()
    for k in expected:
        assert _close(expected[k], browser[k]), k
