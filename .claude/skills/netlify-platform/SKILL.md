---
name: netlify-platform
description: "Configure Netlify for this project: netlify.toml build command, publish dir, PYTHON_VERSION, environment, headers, caching, deploy previews, and what Netlify cannot run. Use for any deployment or netlify.toml question."
---
# Netlify Platform

Read first: every file in `../../../knowledge/netlify-engineer/`.

```toml
[build]
  command = "python -m nltk.downloader -d nltk_data punkt_tab stopwords vader_lexicon && python pipeline/build_data.py --out site/data"
  # deploy previews: [context.deploy-preview] command with a smaller --sample
  publish = "site"
[build.environment]
  PYTHON_VERSION = "3.12"
  NLTK_DATA = "/opt/build/repo/nltk_data"
[[headers]]
  for = "/data/*"
  [headers.values]
    Cache-Control = "public, max-age=300"   # JSON changes every deploy; same for /py/*
```
- `requirements.txt` at repo root is installed automatically.
- Functions are TS/JS only; we use **none**. No Python at request time.
- Deploy Previews for every PR; QA runs e2e against the preview URL.
- Confirm the current build timeout in the Netlify UI before raising sample sizes.
