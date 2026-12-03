# Primary Corpus: LinkedIn Job Postings (2023–2024)

Sources:
- Kaggle original (license, files, columns): https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- Login-free Hugging Face mirror (schema, size): https://hf.co/datasets/datastax/linkedin_job_listings
- Project research: [../../docs/03-dataset.md](../../docs/03-dataset.md) §3.1

| Field | Value |
|-------|-------|
| License | **CC BY-SA 4.0** (Kaggle original, by Arsh Koneru et al.). The HF card has no license tag, so cite the Kaggle original. |
| Rows | 123.8k postings (one `train` split), 31 columns |
| Parquet | 239.6 MB in **2 shards** |
| Shard URLs | `https://huggingface.co/datasets/datastax/linkedin_job_listings/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet` and `.../train/0001.parquet` |

## Columns we use
| Column | Use |
|--------|-----|
| `job_id` | Stable id for samples |
| `company_name` | **Companies** view; ground truth for spaCy `ORG` checks; join key to reviews |
| `title` | **Job titles** view |
| `location` | **Locations** view |
| `description` | **The text** for NLTK and spaCy |
| `skills_desc` | Optional free-text skills field (often empty); can help evaluate skill extraction |
| `formatted_experience_level`, `formatted_work_type`, `remote_allowed` | Optional filters/groupings |

## Sampling rules
- Read only the columns above from both shards.
- Drop rows with an empty `description`. Drop exact duplicate descriptions (reposts).
- Seeded sample `random_state=42`:
  - **NLTK:** 10,000 postings;
  - **spaCy:** a 2,000-posting subset, with each description truncated to 5,000 characters. Raise this only if build timings allow (research range: 2,000–10,000).
- Strip HTML remnants, bullets (•, ·), URLs and emails before NLP (see the text-normalization skill).
- `title` and `location` are free text. Normalize them and bucket rare values as "Other".

## ShareAlike
Our JSON files are statistics derived from this corpus, plus a few description excerpts. Treat them as adaptations:
- credit the source;
- link the CC BY-SA 4.0 license;
- say "sampled and aggregated";
- release `site/data/` under CC BY-SA 4.0.

See [../docs-writer/licenses-and-attribution.md](../docs-writer/licenses-and-attribution.md).
