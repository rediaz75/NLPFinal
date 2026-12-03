"""Load, sample and normalize the job postings (primary) and reviews (secondary).

Sources:
- HF auto-converted Parquet: https://huggingface.co/docs/dataset-viewer/parquet
- pandas.read_parquet(columns=...): https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html
- Postings: https://hf.co/datasets/datastax/linkedin_job_listings (Kaggle arshkon/linkedin-job-postings, CC BY-SA 4.0)
- Reviews: https://hf.co/datasets/sohaibmalik/glassdoor_reviews (Kaggle davidgauthier/glassdoor-job-reviews)
"""

from __future__ import annotations

import http.client
import logging
import os
import re
import shutil
import time
import unicodedata
import urllib.request
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path

import pandas as pd

log = logging.getLogger(__name__)

ROOT = Path(__file__).resolve().parent.parent
HF_URL = "https://huggingface.co/datasets/{repo}/resolve/refs%2Fconvert%2Fparquet/default/train/{shard}.parquet"
POSTINGS_REPO = "datastax/linkedin_job_listings"
POSTINGS_SHARDS = ("0000", "0001")
REVIEWS_REPO = "sohaibmalik/glassdoor_reviews"
REVIEWS_SHARDS = ("0000",)
POST_COLS = ["job_id", "company_name", "title", "location", "description", "skills_desc"]
REVIEW_COLS = ["firm", "overall_rating", "headline", "pros", "cons"]
FALLBACK_POSTINGS = ROOT / "data" / "sample_postings.parquet"
FALLBACK_REVIEWS = ROOT / "data" / "sample_reviews.parquet"
SEED = 42
REVIEWS_PER_COMPANY_CAP = 200

DATASETS = {
    "postings": {
        "name": "LinkedIn Job Postings (2023-2024)",
        "role": "primary",
        "url": "https://www.kaggle.com/datasets/arshkon/linkedin-job-postings",
        "mirror_url": "https://hf.co/datasets/datastax/linkedin_job_listings",
        "license": "CC BY-SA 4.0",
        "license_url": "https://creativecommons.org/licenses/by-sa/4.0/",
        "attribution": "Arsh Koneru et al., Kaggle",
    },
    "reviews": {
        "name": "Glassdoor Job Reviews",
        "role": "secondary (sentiment only)",
        "url": "https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews",
        "mirror_url": "https://hf.co/datasets/sohaibmalik/glassdoor_reviews",
        "license": "Apache-2.0 (Hugging Face mirror tag)",
        "license_url": "https://www.apache.org/licenses/LICENSE-2.0",
        "attribution": "David Gauthier, Kaggle",
    },
    "skills_seed": {
        "name": "data_jobs",
        "role": "skill vocabulary seed",
        "url": "https://hf.co/datasets/lukebarousse/data_jobs",
        "mirror_url": "https://hf.co/datasets/lukebarousse/data_jobs",
        "license": "Apache-2.0",
        "license_url": "https://www.apache.org/licenses/LICENSE-2.0",
        "attribution": "Luke Barousse, Hugging Face",
    },
}


def hf_parquet_url(repo: str, shard: str) -> str:
    return HF_URL.format(repo=repo, shard=shard)


def cached_download(url: str, cache: Path, retries: int = 3) -> Path:
    """Download ``url`` into ``cache`` once; reuse the file on later builds."""
    cache.mkdir(parents=True, exist_ok=True)
    name = url.split("/datasets/")[1].split("/resolve/")[0].replace("/", "_")
    path = cache / f"{name}_{url.rsplit('/', 1)[1]}"
    if path.exists() and path.stat().st_size > 0:
        log.info("cache hit %s", path.name)
        return path
    tmp = path.with_suffix(".part")
    for attempt in range(1, retries + 1):
        try:
            log.info("downloading %s (attempt %d)", url, attempt)
            req = urllib.request.Request(url, headers={"User-Agent": "nlp-final-build"})
            with urllib.request.urlopen(req, timeout=120) as resp, open(tmp, "wb") as fh:
                expected = int(resp.headers.get("Content-Length") or 0)
                shutil.copyfileobj(resp, fh, length=1 << 20)
            if expected and tmp.stat().st_size != expected:
                raise OSError(f"truncated download: {tmp.stat().st_size} of {expected} bytes")
            tmp.replace(path)
            return path
        except (OSError, http.client.HTTPException) as exc:
            log.warning("download failed: %s", exc)
            time.sleep(2 * attempt)
    raise OSError(f"could not download {url}")


# ---------------------------------------------------------------------------
# Metadata normalization (text-normalization skill)
# ---------------------------------------------------------------------------
_COMPANY_SUFFIXES = {
    "inc", "incorporated", "llc", "ltd", "limited", "plc", "corp", "corporation",
    "co", "company", "group", "uk", "us", "usa", "the", "holdings", "lp", "llp",
}


def company_key(name: str | None) -> str:
    """Join key for companies: 'McDonald-s' and "McDonald's" -> 'mcdonalds'."""
    if not name or not isinstance(name, str):
        return ""
    s = unicodedata.normalize("NFKC", name).lower().replace("'", "")
    s = re.sub(r"[^a-z0-9]+", " ", s)
    parts = [p for p in s.split() if p not in _COMPANY_SUFFIXES]
    if len(parts) > 1 and len(parts[-1]) == 1:  # "mcdonald s" from "McDonald-s"
        parts[-2:] = [parts[-2] + parts[-1]]
    return "".join(parts)


def normalize_location(loc: str | None) -> str:
    if not loc or not isinstance(loc, str) or not loc.strip():
        return "United States (unspecified)"
    parts = []
    for p in (x.strip() for x in loc.split(",")):
        if p and p not in parts:
            parts.append(p)
    s = ", ".join(parts)
    return "United States (unspecified)" if s == "United States" else s


_TITLE_PREFIX = re.compile(r"^(senior|sr\.?|junior|jr\.?|lead|principal|staff|entry level|entry-level)\s+", re.I)
_TITLE_SUFFIX = re.compile(r"[\s,\-]+(i{1,3}|iv|v|1|2|3)$", re.I)


def title_display(title: str | None) -> str:
    """Cleaned title for display and grouping: no seniority prefix or level suffix."""
    if not title or not isinstance(title, str):
        return ""
    s = re.sub(r"\s*[\(\[].*?[\)\]]", "", title)  # drop "(Remote)", "[Hybrid]"
    s = re.split(r"\s+[-–|/]\s+", s)[0]       # drop " - Location" tails
    s = re.sub(r"\s+", " ", s).strip()
    for _ in range(2):
        s = _TITLE_PREFIX.sub("", s)
    s = _TITLE_SUFFIX.sub("", s).strip(" ,-")
    return s.title() if s.isupper() and len(s) > 5 else s


def title_key(title: str | None) -> str:
    """Grouping key for titles: the lowercased display form."""
    return title_display(title).lower()


def display_names(keys: pd.Series, originals: pd.Series) -> dict[str, str]:
    """Most common original form per key (ties: alphabetical)."""
    counts: dict[str, Counter] = {}
    for k, o in zip(keys, originals):
        if k:
            counts.setdefault(k, Counter())[str(o).strip()] += 1
    return {k: sorted(c.items(), key=lambda kv: (-kv[1], kv[0]))[0][0] for k, c in counts.items()}


# ---------------------------------------------------------------------------
# Loading
# ---------------------------------------------------------------------------
@dataclass
class LoadResult:
    postings: pd.DataFrame
    reviews: pd.DataFrame
    counts: dict = field(default_factory=dict)
    fallback: dict = field(default_factory=dict)


def _read_shards(paths: list[Path], cols: list[str]) -> pd.DataFrame:
    return pd.concat((pd.read_parquet(p, columns=cols) for p in paths), ignore_index=True)


def _source_paths(repo: str, shards: tuple, fallback: Path, cache: Path, offline: bool) -> tuple[list[Path], bool]:
    if not offline:
        try:
            return [cached_download(hf_parquet_url(repo, s), cache) for s in shards], False
        except OSError as exc:
            # Netlify sets CONTEXT=production for production deploys: never ship the
            # 1,000-row fallback there silently; fail loudly instead.
            if os.environ.get("CONTEXT") == "production" and not os.environ.get("ALLOW_FALLBACK"):
                raise SystemExit(f"download of {repo} failed in a production build: {exc}") from exc
            log.warning("falling back to %s: %s", fallback, exc)
    if not fallback.exists():
        raise SystemExit(f"no data: download failed and fallback {fallback} is missing")
    return [fallback], True


def sample_postings(df: pd.DataFrame, n: int, counts: dict) -> pd.DataFrame:
    counts["postings_read"] = int(len(df))
    df = df.dropna(subset=["description"])
    df = df[df["description"].str.strip().str.len() > 50]
    counts["postings_with_description"] = int(len(df))
    df = df.drop_duplicates(subset=["description"])
    counts["postings_deduplicated"] = int(len(df))
    if len(df) > n:
        df = df.sample(n=n, random_state=SEED)
    df = df.reset_index(drop=True)
    df["job_id"] = df["job_id"].astype(str)
    df["company_name"] = df["company_name"].fillna("").astype(str).str.strip()
    df["company_key"] = df["company_name"].map(company_key)
    df["location_norm"] = df["location"].map(normalize_location)
    df["title"] = df["title"].fillna("").astype(str).str.strip()
    df["title_display"] = df["title"].map(title_display)
    df["title_key"] = df["title_display"].str.lower()
    counts["postings_sampled"] = int(len(df))
    return df


def sample_reviews(df: pd.DataFrame, n: int, company_keys: set[str], counts: dict) -> pd.DataFrame:
    counts["reviews_read"] = int(len(df))
    for col in ("headline", "pros", "cons"):
        df[col] = df[col].fillna("").astype(str).str.strip()
    df = df[(df["pros"] != "") | (df["cons"] != "")]
    df = df.dropna(subset=["overall_rating"]).drop_duplicates(subset=["firm", "headline", "pros", "cons"])
    counts["reviews_clean"] = int(len(df))
    df = df.assign(company_key=df["firm"].map(company_key))
    matched = df[df["company_key"].isin(company_keys)]
    matched = (
        matched.sample(frac=1.0, random_state=SEED)
        .groupby("company_key", sort=True, group_keys=False)
        .head(REVIEWS_PER_COMPANY_CAP)
    )
    if len(matched) > n:
        matched = matched.sample(n=n, random_state=SEED)
    rest = df.drop(index=matched.index)
    top_up = rest.sample(n=min(len(rest), max(0, n - len(matched))), random_state=SEED)
    out = pd.concat([matched.assign(matched=True), top_up.assign(matched=False)])
    out = out.sort_index().reset_index(drop=True)
    out["overall_rating"] = out["overall_rating"].astype(int)
    counts["reviews_matched_to_postings"] = int(out["matched"].sum())
    counts["reviews_sampled"] = int(len(out))
    return out


def load(
    n_postings: int,
    n_reviews: int,
    cache: Path,
    offline: bool = False,
    postings_path: Path | None = None,
    reviews_path: Path | None = None,
) -> LoadResult:
    counts: dict = {}
    fallback = {"postings": False, "reviews": False}
    if postings_path:
        p_paths = [postings_path]
    else:
        p_paths, fallback["postings"] = _source_paths(POSTINGS_REPO, POSTINGS_SHARDS, FALLBACK_POSTINGS, cache, offline)
    posts = sample_postings(_read_shards(p_paths, POST_COLS), n_postings, counts)
    if reviews_path:
        r_paths = [reviews_path]
    else:
        r_paths, fallback["reviews"] = _source_paths(REVIEWS_REPO, REVIEWS_SHARDS, FALLBACK_REVIEWS, cache, offline)
    keys = set(posts["company_key"]) - {""}
    reviews = sample_reviews(_read_shards(r_paths, REVIEW_COLS), n_reviews, keys, counts)
    return LoadResult(posts, reviews, counts, fallback)
