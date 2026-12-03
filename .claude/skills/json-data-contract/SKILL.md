---
name: json-data-contract
description: "Design, validate and evolve the static JSON files the build writes to site/data/ (schemas in pipeline/schemas/, size limits, field names). Use when producing or consuming any site/data/*.json file."
---
# JSON Data Contract

Read first: `../../../knowledge/data-engineer/json-contract.md` (the canonical table of files and shapes).

- One JSON Schema (draft 2020-12) per file in `pipeline/schemas/`. The build validates before writing; QA validates again in tests.
- Each file < 1 MB; lists capped (top 200); numbers rounded to 4 decimals.
- Field names: `snake_case`, counts are `count`, documents are `reviews`, sentiment is `mean_compound`.
- Breaking change (rename/remove/retype) → bump `meta.json.schema_version` and get orchestrator approval; front end updated in the same PR.
- Front end must tolerate missing optional fields.
