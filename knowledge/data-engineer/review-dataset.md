# Primary Corpus: Glassdoor Employee Reviews

Sources:
- Hugging Face dataset card and viewer metadata: https://hf.co/datasets/sohaibmalik/glassdoor_reviews
- Original Kaggle dataset: https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews ("A large dataset of job reviews with textual features and numerical targets"; mostly UK reviews)

| Field | Value |
|-------|-------|
| HF license tag | `apache-2.0` (it appears to be a re-upload of the Kaggle data, so cite both) |
| Rows | 838.6k (one `train` split) |
| Parquet size | 135.2 MB, 1 file |
| Parquet URL | `https://huggingface.co/datasets/sohaibmalik/glassdoor_reviews/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet` |

## Schema (18 columns)
| Column | Type | Use |
|--------|------|-----|
| `firm` | string | **Companies** view (normalize names) |
| `date_review` | string | Optional time filter |
| `job_title` | string | **Job titles** view |
| `current` | string | Current vs. former employee |
| `location` | string | **Locations** view |
| `overall_rating` | int64 (1–5) | **Ground truth** to evaluate VADER |
| `work_life_balance`, `culture_values`, `diversity_inclusion`, `career_opp`, `comp_benefits`, `senior_mgmt` | float64 | Sub-ratings (many nulls) |
| `recommend`, `ceo_approv`, `outlook` | string | Categorical opinions |
| `headline` | string | **Text**: short summary |
| `pros` | string | **Text**: positives |
| `cons` | string | **Text**: negatives |

## Sampling rules
- Columns to read: `firm, job_title, location, overall_rating, headline, pros, cons, date_review`.
- Drop rows where `pros` and `cons` are both empty. Strip whitespace. Drop exact duplicate texts.
- Seeded sample: `df.sample(n=N, random_state=42)`. N = 20,000 by default (VADER is cheap; spaCy is the bottleneck, so spaCy can run on a 5,000 sub-sample).
- Optionally stratify by firm, keeping the top ~50 firms by review count, so company views have enough reviews.
- `job_title` and `location` are free text with variants ("Anonymous Employee", blank, "London, England, England"). Normalize them and bucket rare values as "Other".
