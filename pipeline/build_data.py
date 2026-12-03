"""Netlify build step: run NLTK and spaCy over job postings, VADER over reviews,
and write static JSON to site/data/.

Usage (production, see netlify.toml):
    python pipeline/build_data.py --out site/data
Local proof:
    NLTK_DATA=$PWD/nltk_data python pipeline/build_data.py --sample 1000 --spacy-sample 300 --reviews 3000 --out site/data
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import logging
import os
import platform
import shutil
import sys
import time
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))

import nltk  # noqa: E402

import nlp_core  # noqa: E402
import nltk_stage  # noqa: E402
from load import DATASETS, SEED, display_names, load  # noqa: E402

log = logging.getLogger("build_data")
SCHEMA_VERSION = 2
SITE = ROOT / "site"
SKILLS_TXT = HERE / "patterns" / "skills.txt"
MAX_JSON_BYTES = 1_000_000


class Timer:
    def __init__(self) -> None:
        self.timings: dict[str, float] = {}

    def __call__(self, name: str):
        timer = self

        class _Ctx:
            def __enter__(self):
                self.t = time.perf_counter()
                log.info("stage %s ...", name)

            def __exit__(self, *exc):
                timer.timings[name] = round(time.perf_counter() - self.t, 2)
                log.info("stage %s done in %.2fs", name, timer.timings[name])

        return _Ctx()


def read_vocab() -> list[str]:
    lines = SKILLS_TXT.read_text(encoding="utf-8").splitlines()
    vocab = [ln.strip() for ln in lines if ln.strip() and not ln.startswith("#")]
    if not vocab:
        raise SystemExit(f"empty skill vocabulary: {SKILLS_TXT}")
    keys = [nlp_core.skill_key(s) for s in vocab]
    if len(set(keys)) != len(keys):
        raise SystemExit("skills.txt has entries with the same skill_key (NLTK and spaCy would disagree)")
    odd = [s for s in vocab if s != s.lower() and s not in nlp_core.CASE_SENSITIVE_SKILLS]
    if odd:
        raise SystemExit(f"skills.txt: only {sorted(nlp_core.CASE_SENSITIVE_SKILLS)} may be upper case: {odd[:5]}")
    return vocab


def write_json(out: Path, name: str, obj, schemas: Path | None = None) -> None:
    if schemas is not None:
        validate(obj, schemas / f"{name}.schema.json", name)
    text = json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
    size = len(text.encode("utf-8"))
    if size > MAX_JSON_BYTES:
        raise SystemExit(f"{name}.json is {size} bytes (> 1 MB budget)")
    (out / f"{name}.json").write_text(text, encoding="utf-8")
    log.info("wrote %s.json (%d bytes)", name, size)


def validate(obj, schema_path: Path, name: str) -> None:
    import jsonschema

    schema = json.loads(schema_path.read_text(encoding="utf-8"))
    try:
        jsonschema.Draft202012Validator(schema).validate(obj)
    except jsonschema.ValidationError as exc:
        raise SystemExit(f"{name}.json does not match its schema: {exc.message} at {list(exc.path)}") from exc


# ---------------------------------------------------------------------------
# Group tables: companies, locations, titles (structured columns + NLTK skills)
# ---------------------------------------------------------------------------
def _top_skills(sets: list[set[str]], k: int = 5) -> list[str]:
    c = Counter(s for st in sets for s in st)
    return [s for s, _ in sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[:k]]


def group_table(posts, sets, key_col: str, names: dict[str, str], min_postings: int, top: int = 200):
    groups: dict[str, list[int]] = {}
    for i, key in enumerate(posts[key_col]):
        if key:
            groups.setdefault(key, []).append(i)
    rows = [
        {"key": k, "name": names.get(k, k), "postings": len(ix), "top_skills": _top_skills([sets[i] for i in ix])}
        for k, ix in groups.items()
    ]
    rows.sort(key=lambda r: (-r["postings"], r["name"]))
    kept = [r for r in rows if r["postings"] >= min_postings][:top]
    other = sum(r["postings"] for r in rows) - sum(r["postings"] for r in kept)
    return kept, other


def groups_json(posts, sets, sentiment: dict, min_postings: int) -> dict[str, dict]:
    n = len(posts)
    company_names = display_names(posts["company_key"], posts["company_name"])
    title_names = display_names(posts["title_key"], posts["title_display"])
    loc_names = {k: k for k in posts["location_norm"]}
    by_company = {c["company"]: c for c in sentiment["by_company"]}
    rows, _ = group_table(posts, sets, "company_key", company_names, 1, top=10_000)
    with_sent = [r for r in rows if r["name"] in by_company]
    companies = (rows[:200] + [r for r in with_sent if r not in rows[:200]])
    companies.sort(key=lambda r: (-r["postings"], r["name"]))
    comp_out = []
    for r in companies:
        s = by_company.get(r["name"])
        sent = {"mean_compound": s["mean_compound"], "n": s["n"]} if s else None
        comp_out.append({"company": r["name"], "postings": r["postings"], "top_skills": r["top_skills"], "review_sentiment": sent})
    locs, loc_other = group_table(posts, sets, "location_norm", loc_names, min_postings)
    titles, title_other = group_table(posts, sets, "title_key", title_names, min_postings)
    base = {"library": "nltk", "n_postings": n}
    return {
        "companies": {**base, "method": "company_name column + NLTK skill matches; sentiment from VADER on Glassdoor reviews (n >= 30)",
                      "companies": comp_out},
        "locations": {**base, "min_postings": min_postings, "other_postings": loc_other,
                      "locations": [{"location": r["name"], "postings": r["postings"], "top_skills": r["top_skills"]} for r in locs]},
        "titles": {**base, "min_postings": min_postings, "other_postings": title_other,
                   "titles": [{"title": r["name"], "postings": r["postings"], "top_skills": r["top_skills"]} for r in titles]},
    }


# ---------------------------------------------------------------------------
# Browser files: site/py/
# ---------------------------------------------------------------------------
def nltk_data_dir() -> Path:
    for p in [os.environ.get("NLTK_DATA", ""), *nltk.data.path]:
        if p and (Path(p) / "corpora" / "stopwords" / "english").exists():
            return Path(p)
    raise SystemExit("NLTK stopwords not found: run python -m nltk.downloader -d nltk_data stopwords and set NLTK_DATA")


def write_browser_files(site: Path) -> None:
    """Copy the shared module and zip the English stopwords (only) for Pyodide."""
    py = site / "py"
    py.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(HERE / "nlp_core.py", py / "nlp_core.py")
    shutil.copyfile(HERE / "domain_stopwords.txt", py / "domain_stopwords.txt")
    src = nltk_data_dir() / "corpora" / "stopwords" / "english"
    with zipfile.ZipFile(py / "nltk_data.zip", "w", zipfile.ZIP_DEFLATED) as zf:
        info = zipfile.ZipInfo("corpora/stopwords/english", date_time=(2024, 1, 1, 0, 0, 0))
        info.compress_type = zipfile.ZIP_DEFLATED
        zf.writestr(info, src.read_bytes())
    log.info("wrote site/py/ (nlp_core.py, domain_stopwords.txt, nltk_data.zip)")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------
def parse_args(argv: list[str] | None) -> argparse.Namespace:
    default_cache = Path(os.environ.get("NETLIFY_CACHE_DIR", ROOT / "build" / "cache")) / "hf-parquet"
    ap = argparse.ArgumentParser(description="Build static JSON for the Job Posting Skills Finder.")
    ap.add_argument("--sample", type=int, default=10_000, help="postings for NLTK (seeded)")
    ap.add_argument("--spacy-sample", type=int, default=2_000, help="subset of postings for spaCy")
    ap.add_argument("--reviews", type=int, default=20_000, help="Glassdoor reviews for VADER")
    ap.add_argument("--spacy-max-chars", type=int, default=5_000)
    ap.add_argument("--out", type=Path, default=SITE / "data")
    ap.add_argument("--cache", type=Path, default=default_cache)
    ap.add_argument("--offline", action="store_true", help="use the committed fallback samples")
    ap.add_argument("--postings", type=Path, default=None, help="local postings Parquet (tests)")
    ap.add_argument("--reviews-file", type=Path, default=None, help="local reviews Parquet (tests)")
    ap.add_argument("--min-group", type=int, default=None, help="min postings per location/title")
    ap.add_argument("--no-eval", action="store_true")
    ap.add_argument("--no-browser-files", action="store_true")
    return ap.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s %(message)s")
    args = parse_args(argv)
    out: Path = args.out
    out.mkdir(parents=True, exist_ok=True)
    schemas = HERE / "schemas"
    t = Timer()
    total = time.perf_counter()

    with t("load"):
        data = load(args.sample, args.reviews, args.cache, args.offline, args.postings, args.reviews_file)
        posts, reviews = data.postings, data.reviews
        vocab = read_vocab()
        stop = nlp_core.load_stopwords()
    if posts.empty or reviews.empty:
        raise SystemExit("no postings or reviews after sampling")

    with t("nltk_tokenize"):
        seg_docs = nltk_stage.segment_corpus(posts["description"])
        docs = nltk_stage.flatten(seg_docs)
    with t("nltk_words"):
        top_words = nltk_stage.top_words(docs, stop)
    with t("nltk_collocations"):
        colloc = nltk_stage.collocations(seg_docs, stop)
    with t("nltk_skills"):
        sets = nltk_stage.skill_sets(docs, vocab)
        skills_nltk = nltk_stage.skills_nltk(sets)
    del docs, seg_docs
    with t("vader_reviews"):
        scored = nltk_stage.score_reviews(reviews)
        company_names = display_names(posts["company_key"], posts["company_name"])
        sentiment = nltk_stage.sentiment(scored, company_names)

    with t("spacy"):
        import spacy_stage

        n_spacy = min(args.spacy_sample, len(posts))
        sp = spacy_stage.run(posts.head(n_spacy), vocab, max_chars=args.spacy_max_chars)

    with t("groups"):
        min_group = args.min_group or max(3, round(20 * len(posts) / 10_000))
        groups = groups_json(posts, sets, sentiment, min_group)

    outputs = {
        "top_words": top_words,
        "collocations": colloc,
        "skills_nltk": skills_nltk,
        "sentiment": sentiment,
        "skills": sp["skills"],
        "skills_in_context": sp["skills_in_context"],
        "entities": sp["entities"],
        "noun_chunks": sp["noun_chunks"],
        "samples": sp["samples"],
        "skill_vocab": {"library": "none", "size": len(vocab), "skills": vocab},
        **groups,
    }
    with t("write_json"):
        for name, obj in outputs.items():
            write_json(out, name, obj, schemas)
        if not args.no_browser_files:
            write_browser_files(out.parent if out.name == "data" else SITE)

    if not args.no_eval:
        with t("evaluate"):
            import evaluate

            ev = evaluate.run(
                scored=scored, colloc=colloc, vocab=vocab, sentiment=sentiment,
                entities=sp["entities"], n_postings=len(posts), n_spacy=n_spacy,
            )
            write_json(out, "eval", ev, schemas)

    t.timings["total"] = round(time.perf_counter() - total, 2)
    meta = build_meta(args, data, vocab, n_spacy, t.timings)
    write_json(out, "meta", meta, schemas)
    log.info("build finished in %.1fs", t.timings["total"])
    return 0


def build_meta(args, data, vocab: list[str], n_spacy: int, timings: dict) -> dict:
    import spacy

    rows = {"postings": len(data.postings), "reviews": len(data.reviews), "skills_seed": None}
    datasets = []
    for key, d in DATASETS.items():
        datasets.append({**d, "rows_used": rows[key], "fallback": data.fallback.get(key, False)})
    return {
        "library": "none",
        "schema_version": SCHEMA_VERSION,
        "app": "Job Posting Skills Finder",
        "datasets": datasets,
        "derived_data_license": "CC BY-SA 4.0 (sampled and aggregated from LinkedIn Job Postings)",
        "seed": SEED,
        "samples": {"nltk_postings": len(data.postings), "spacy_postings": n_spacy,
                    "spacy_max_chars": args.spacy_max_chars, "reviews": len(data.reviews)},
        "counts": data.counts,
        "built_at": dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat(),
        "versions": {"python": platform.python_version(), "nltk": nltk.__version__,
                     "spacy": spacy.__version__, "model": "en_core_web_sm-3.8.0",
                     "pyodide": "314.0.8"},
        "timings": timings,
        "skill_vocab_size": len(vocab),
    }


if __name__ == "__main__":
    sys.exit(main())
