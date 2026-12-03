# Hugging Face Auto-converted Parquet

Source: https://huggingface.co/docs/dataset-viewer/parquet

> "the dataset viewer automatically converts every dataset to the Parquet format."

> "The Parquet files are published to the Hub on a specific `refs/convert/parquet` branch ... that parallels the `main` branch."

> "In order for the dataset viewer to generate a Parquet version of a dataset, the dataset must be public"

## Why Parquet
> "only the necessary columns are read from disk (projection pushdown) ... entire row groups are skipped if the statistics stored in its metadata do not match the data of interest ... the data is compressed"

## Finding files
- Dataset viewer API: `https://datasets-server.huggingface.co/parquet?dataset=<owner>/<name>` returns `parquet_files` with `url`, `filename` and `size`.
- Hub API: `https://huggingface.co/api/datasets/<owner>/<name>/parquet` returns URLs per subset and split.
- Shard URL pattern: `https://huggingface.co/datasets/<owner>/<name>/resolve/refs%2Fconvert%2Fparquet/<config>/<split>/0000.parquet`.
- "Big datasets are partitioned into Parquet files (shards) of about 500MB each."
- Parquet can be partial for datasets over 5 GB (split dir prefixed `partial-`). Ours are 239.6 MB (postings, 2 shards) and 135.2 MB (reviews, 1 file), so both are complete.

## Build-time notes
- Public datasets need no token. Our build sends **no credentials**.
- Download each file once per build into `$NETLIFY_CACHE_DIR` (or `build/cache/`), and skip the download if the file exists and its size matches.
- Fallback: a committed small sample (`data/sample_postings.parquet` and `data/sample_reviews.parquet`, about 1,000–2,000 rows each) so the build works if Hugging Face is unreachable.
