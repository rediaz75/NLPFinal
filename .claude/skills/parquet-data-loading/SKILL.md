---
name: parquet-data-loading
description: "Load the Glassdoor reviews Parquet from Hugging Face with pandas/pyarrow (column projection, caching, offline fallback) and draw a seeded sample. Use for pipeline/load.py and any dataset reading."
---
# Parquet Data Loading

Read first: `../../../knowledge/data-engineer/hf-parquet.md`, `pandas-read-parquet.md`, `review-dataset.md`.

```python
URL = "https://huggingface.co/datasets/sohaibmalik/glassdoor_reviews/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet"
COLS = ["firm","job_title","location","overall_rating","headline","pros","cons","date_review"]
cache = Path(os.environ.get("NETLIFY_CACHE_DIR", "build/cache")) / "glassdoor.parquet"
if not cache.exists(): urllib.request.urlretrieve(URL, cache)   # ~135 MB, once
df = pd.read_parquet(cache, columns=COLS)
df = df.dropna(subset=["pros","cons"], how="all").drop_duplicates(subset=["pros","cons"])
df = df.sample(n=min(N, len(df)), random_state=42)
```
- No credentials. If download fails, fall back to the committed `data/sample_reviews.parquet` and record `"fallback": true` in meta.json.
- Record row counts before/after each filter in meta.json.
