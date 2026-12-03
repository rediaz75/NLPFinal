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
COLS = ["firm", "job_title", "location", "overall_rating", "headline", "pros", "cons", "date_review"]
df = pd.read_parquet(LOCAL_OR_URL, columns=COLS)
df = df.dropna(subset=["pros", "cons"], how="all").sample(n=20000, random_state=42)
```
Memory: 135 MB of compressed Parquet with 8 text columns fits in the build machine's memory. Reading by column keeps it small.
