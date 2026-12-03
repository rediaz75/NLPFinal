"""Write tests/fixtures/parity_expected.json: CPython nlp_core.analyze() output for the
parity fixtures (knowledge/qa-evaluator/parity-testing.md step 3). Re-run after changing
nlp_core.py, domain_stopwords.txt or skills.txt:  python tests/parity/make_expected.py
"""

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "pipeline"))

import build_data  # noqa: E402
import nlp_core  # noqa: E402

FIX = ROOT / "tests" / "fixtures"


def expected() -> dict:
    vocab = build_data.read_vocab()
    docs = json.loads((FIX / "parity_postings.json").read_text(encoding="utf-8"))
    return {d["id"]: nlp_core.analyze(d["text"], vocab) for d in docs}


if __name__ == "__main__":
    out = FIX / "parity_expected.json"
    out.write_text(json.dumps(expected(), ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8")
    print(f"wrote {out}")
