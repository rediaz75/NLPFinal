"""Build pipeline/patterns/skills.txt (run by hand, output is committed).

Sources (knowledge/data-engineer/skill-vocabulary.md):
1. ``lukebarousse/data_jobs`` (Apache-2.0) ``job_skills`` column: the tech/data seed.
   https://hf.co/datasets/lukebarousse/data_jobs
2. ``patterns/general_skills.txt``: skills for all industries.
3. ``patterns/skills_from_collocations.txt``: skills found in the NLTK LLR
   bigram list of the postings sample (agent-reviewed, needs human spot-check).
Ambiguous English words from the seed are removed (``excluded_seed_skills.txt``).
"R" and "C" are kept only in their case-sensitive form.

Usage: python pipeline/make_skill_vocab.py [--data-jobs PATH]
"""

from __future__ import annotations

import argparse
import ast
import logging
import sys
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import nlp_core  # noqa: E402
from load import cached_download, hf_parquet_url  # noqa: E402

PATTERNS = HERE / "patterns"
DATA_JOBS = "lukebarousse/data_jobs"
CASE_MAP = {"r": "R", "c": "C"}
MIN_SEED_COUNT = 20

log = logging.getLogger("make_skill_vocab")


def read_list(path: Path) -> list[str]:
    if not path.exists():
        return []
    lines = path.read_text(encoding="utf-8").splitlines()
    return [ln.strip() for ln in lines if ln.strip() and not ln.strip().startswith("#")]


def seed_skills(parquet: Path) -> list[str]:
    import pandas as pd

    df = pd.read_parquet(parquet, columns=["job_skills"]).dropna()
    counts = Counter(s for row in df["job_skills"] for s in ast.literal_eval(row))
    excluded = set(read_list(PATTERNS / "excluded_seed_skills.txt"))
    keep = [s for s, c in counts.items() if c >= MIN_SEED_COUNT and s not in excluded]
    return [CASE_MAP.get(s, s.lower()) for s in keep]


def build(parquet: Path) -> list[str]:
    sources = seed_skills(parquet)
    sources += [s.lower() for s in read_list(PATTERNS / "general_skills.txt")]
    sources += [s.lower() for s in read_list(PATTERNS / "skills_from_collocations.txt")]
    seen: dict[str, str] = {}
    for skill in sources:
        key = nlp_core.skill_key(skill)
        if key and key not in seen:
            seen[key] = skill
    return sorted(seen.values(), key=str.lower)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(levelname)s %(message)s")
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--data-jobs", type=Path, default=None)
    ap.add_argument("--cache", type=Path, default=Path("build/cache"))
    args = ap.parse_args(argv)
    parquet = args.data_jobs or cached_download(hf_parquet_url(DATA_JOBS, "0000"), args.cache)
    skills = build(parquet)
    out = PATTERNS / "skills.txt"
    out.write_text("\n".join(skills) + "\n", encoding="utf-8")
    log.info("wrote %d skills to %s", len(skills), out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
