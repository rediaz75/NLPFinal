---
name: dataset-licensing
description: "Check and state dataset and library licenses and write correct attribution for the app footer, README and report. Use whenever a dataset, model or library is added or credited."
---
# Dataset Licensing

Read first: `../../../knowledge/docs-writer/licenses-and-attribution.md`.

- Primary data: LinkedIn job postings, Kaggle `arshkon/linkedin-job-postings` (**CC BY-SA 4.0**), HF mirror `datastax/linkedin_job_listings`. **ShareAlike:** our derived `site/data/*.json` is shared under CC BY-SA 4.0; say so in the footer and README.
- Secondary data: Glassdoor reviews, HF mirror `sohaibmalik/glassdoor_reviews` (Apache-2.0 tag) of Kaggle `davidgauthier/glassdoor-job-reviews`. **Credit both.**
- Skill vocabulary seed: `lukebarousse/data_jobs` (Apache-2.0).
- We publish only aggregates plus ~20 short posting excerpts. Never republish the full datasets.
- Write `license`, `source_urls` into `meta.json`; the footer reads them.
- New dataset? Record license, URL, attribution text and any ShareAlike obligation before using it (CC BY-SA 4.0 forces derivatives under the same license).
- Libraries: NLTK Apache-2.0, spaCy + en_core_web_sm MIT, Pyodide MPL-2.0, Chart.js MIT.
