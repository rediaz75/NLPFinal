# pandas.read_parquet

Source: https://pandas.pydata.org/docs/reference/api/pandas.read_parquet.html (pandas 3.1 docs)

`pandas.read_parquet(path, engine='pyarrow', columns=None, storage_options=None, dtype_backend=..., filesystem=None, filters=None, **kwargs)`

| Parameter | Notes |
|-----------|-------|
| `path` | String, path object or file-like object. **URLs are accepted.** |
| `engine` | `'pyarrow'` (default) or `'fastparquet'`. `'auto'` is deprecated. Install `pyarrow`. |
| `columns` | "If not None, only these columns will be read from the file." **Always pass this.** |
| `filters` | Row filters pushed down to the reader, e.g. `[("overall_rating", ">=", 1)]` |
| `storage_options` | Extra options for remote storage connections |
| `dtype_backend` | e.g. `"pyarrow"` for Arrow-backed dtypes |

```python
import pandas as pd
POST_COLS = ["job_id", "company_name", "title", "location", "description", "skills_desc", "formatted_experience_level"]
posts = pd.concat(pd.read_parquet(f, columns=POST_COLS) for f in POSTING_SHARDS)   # 2 shards
posts = posts.dropna(subset=["description"]).drop_duplicates(subset=["description"]).sample(n=10000, random_state=42)

REVIEW_COLS = ["firm", "overall_rating", "headline", "pros", "cons"]
reviews = pd.read_parquet(REVIEW_FILE, columns=REVIEW_COLS)
```
Memory: read one posting shard at a time with only the needed columns, sample, then concatenate. This fits in the build machine's memory. Reading by column keeps it small.
