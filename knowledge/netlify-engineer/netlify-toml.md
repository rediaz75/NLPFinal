# netlify.toml (File-based Configuration)

Source: https://docs.netlify.com/build/configure-builds/file-based-configuration/

> "settings specified in `netlify.toml` override any corresponding settings in the Netlify UI."

> "All paths configured in the `netlify.toml` should be absolute paths relative to the base directory, which is the root by default (`/`)."

## [build]
> "The `[build]` command runs in the Bash shell, allowing you to add Bash-compatible syntax to the command."

Keys: `base`, `publish`, `command`, `environment`, `processing`.
```toml
[build]
  command = "python -m nltk.downloader -d build/nltk_data punkt_tab stopwords vader_lexicon && python pipeline/build_data.py --sample 20000 --out site/data"
  publish = "site"

[build.environment]
  PYTHON_VERSION = "3.12"
  NLTK_DATA = "/opt/build/repo/build/nltk_data"
```

## Deploy contexts
Context-aware keys (`[build]`, `[[plugins]]`, `[[headers]]` via workaround) can be overridden per context:
`[context.production]`, `[context.deploy-preview]` (from pull requests), `[context.branch-deploy]`, `[context.dev]` (Netlify Dev).
Project use: a smaller `--sample` in `[context.deploy-preview]` makes previews fast.

## Headers
```toml
[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
```
> "By default, headers set in the `netlify.toml` are global for all builds and cannot be scoped for specific branches or deploy contexts."

Project headers:
- `for = "/data/*"`: `Cache-Control = "public, max-age=300"` (the JSON changes on every deploy).
- If Pyodide is self-hosted: `for = "/pyodide/*.wasm"` with `Content-Type = "application/wasm"`.

## Ignore builds
> "To override the default check with a custom workflow, you can use the `ignore` attribute in `netlify.toml`. This allows you to specify a Bash or Node.js command to determine whether the site needs rebuilding or not."
