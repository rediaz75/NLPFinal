# Secondary Corpus: Glassdoor Employee Reviews (Sentiment Only)

Role: these reviews feed **VADER sentiment per company** only. The skills, words, phrases, entities, companies, locations and titles views come from the job postings ([postings-dataset.md](postings-dataset.md)). Join reviews to postings on a normalized company name (lowercase; strip inc/llc/ltd/plc, punctuation). Expect only a partial overlap: Glassdoor is UK-heavy and LinkedIn is US-heavy.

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
| `firm` | string | Join key to postings `company_name` (normalize) |
| `date_review` | string | Optional time filter |
| `job_title` | string | Not used |
| `current` | string | Current vs. former employee |
| `location` | string | Not used |
| `overall_rating` | int64 (1–5) | **Ground truth** to evaluate VADER |
| `work_life_balance`, `culture_values`, `diversity_inclusion`, `career_opp`, `comp_benefits`, `senior_mgmt` | float64 | Sub-ratings (many nulls) |
| `recommend`, `ceo_approv`, `outlook` | string | Categorical opinions |
| `headline` | string | **Text**: short summary |
| `pros` | string | **Text**: positives |
| `cons` | string | **Text**: negatives |

## Sampling rules
- Columns to read: `firm, overall_rating, headline, pros, cons`.
- Keep reviews whose normalized `firm` matches a company in the postings sample first, **capped at 200 per company** so one large firm (IBM has about 60k reviews) cannot fill the sample. Then top up with a random sample to 20,000 reviews (`random_state=42`) for the overall sentiment and evaluation numbers.
- Join key (as built): lowercase, remove punctuation, drop legal suffixes, remove all spaces, so "McDonald-s" = "McDonald's" and "J-P-Morgan" = "J.P. Morgan".
- Drop rows where `pros` and `cons` are both empty. Drop exact duplicates.
- Show per-company sentiment only when a company has at least 30 matched reviews.
