---
name: build-performance
description: "Keep the Netlify build fast and memory-safe: sample sizes, nlp.pipe batching, disabled spaCy components, caching downloads, timing each stage. Use when the build is slow or when changing sample sizes."
---
# Build Performance

Read first: `../../../knowledge/netlify-engineer/build-image-and-python.md`, `../../../knowledge/spacy-expert/pipelines.md`.

| Stage | Budget | Lever |
|-------|--------|-------|
| pip install (spaCy + model ~12 MB) | ~1–2 min | Netlify caches pip; pin versions |
| Parquet download (postings 239.6 MB + reviews 135.2 MB) | 1–2 min | cache in `$NETLIFY_CACHE_DIR` |
| NLTK on 10k postings + VADER on 20k reviews | 1–2 min | FreqDist and VADER are fast; collocation finders need memory, so apply freq filters early |
| spaCy on 2k postings | 2–4 min (measure) | `nlp.pipe(batch_size=256)`, `select_pipes`, truncate 5,000 chars, `n_process=1` |
| Write JSON | seconds | |

- Log `time.perf_counter()` per stage into `meta.json.timings`.
- Measure locally first: `time python pipeline/build_data.py --sample 1000` and extrapolate linearly.
- Read only needed Parquet columns; `del df` large frames after sampling.
