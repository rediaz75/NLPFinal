---
name: parquet-data-loading
description: "Load the LinkedIn job postings Parquet (primary, 2 shards) and the Glassdoor reviews Parquet (secondary) from Hugging Face with pandas/pyarrow (column projection, caching, offline fallback) and draw a seeded sample. Use for pipeline/load.py and any dataset reading."
---
# Parquet Data Loading

Read first: `../../../knowledge/data-engineer/hf-parquet.md`, `pandas-read-parquet.md`, `postings-dataset.md`, `reviews-dataset.md`.

```python
HF = "https://huggingface.co/datasets/{}/resolve/refs%2Fconvert%2Fparquet/default/train/{}.parquet"
POSTINGS = [HF.format("datastax/linkedin_job_listings", s) for s in ("0000", "0001")]
REVIEWS  = [HF.format("sohaibmalik/glassdoor_reviews", "0000")]
cache = Path(os.environ.get("NETLIFY_CACHE_DIR", "build/cache"))
def fetch(url):                       # download once per cache
    p = cache / url.split("/datasets/")[1].replace("/", "_")
    if not p.exists(): urllib.request.urlretrieve(url, p)
    return p
POST_COLS = ["job_id","company_name","title","location","description","skills_desc"]
posts = pd.concat(pd.read_parquet(fetch(u), columns=POST_COLS) for u in POSTINGS)
posts = posts.dropna(subset=["description"]).drop_duplicates(subset=["description"]).sample(n=10000, random_state=42)
reviews = pd.read_parquet(fetch(REVIEWS[0]), columns=["firm","overall_rating","headline","pros","cons"])
```
- No credentials. If a download fails, fall back to the committed `data/sample_postings.parquet` / `data/sample_reviews.parquet` and record `"fallback": true` in meta.json.
- Record row counts before/after each filter in meta.json.
