# 3. Free, Public Datasets

## 3.0 A Note on "Review Dataset"

The app analyzes **job postings**: skills, companies, locations and titles. That needs a **job-postings** corpus with free-text descriptions. VADER sentiment, however, only gives useful results on opinionated text, and job ads are uniformly upbeat. So we recommend **two** datasets:

1. **Primary: job postings.** Used for skill words, collocations, NER, companies, locations and titles.
2. **Secondary: employee reviews.** Used for VADER sentiment per company, joined on company name. This is the "review dataset".

Both can be downloaded **without login** from Hugging Face as Parquet, which matters for an automated Netlify build.

## 3.1 Primary: LinkedIn Job Postings (2023–2024)

| | |
|---|---|
| **Original** | Kaggle `arshkon/linkedin-job-postings`, https://www.kaggle.com/datasets/arshkon/linkedin-job-postings |
| **License** | **CC BY-SA 4.0**, as shown on the Kaggle page. Credit the author (Arsh Koneru) and share derivatives under the same license. |
| **Size** | 124,000+ postings from 2023–2024. Main file `postings.csv` is about 517 MB. |
| **Login-free copy** | Hugging Face `datastax/linkedin_job_listings`, https://hf.co/datasets/datastax/linkedin_job_listings. It has 123.8k rows, 31 columns, and 239.6 MB of Parquet split into 2 files. The HF card has no license tag, so **cite the Kaggle original and its CC BY-SA 4.0 license**. |
| **Key columns** | `job_id`, `company_name`, `title`, `description`, `location`, `skills_desc`, `formatted_experience_level`, `formatted_work_type`, `remote_allowed`, `min_salary`/`med_salary`/`max_salary`, `pay_period`, `normalized_salary`, `listed_time` |
| **Extra tables (Kaggle only)** | `companies.csv` (name, description, size, HQ city, state and country), `employee_counts.csv`, plus per-posting benefits, skills and industries files |
| **Why it fits** | It has **all four things the app shows**: full `description` text for NLTK and spaCy, plus structured `company_name`, `location` and `title` to use as ground truth and for grouping. It covers all industries, not only tech. |

Direct Parquet URLs (HF auto-converted, no auth):

```
https://huggingface.co/datasets/datastax/linkedin_job_listings/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet
https://huggingface.co/datasets/datastax/linkedin_job_listings/resolve/refs%2Fconvert%2Fparquet/default/train/0001.parquet
```

Loading a sample:

```python
import pandas as pd
cols = ["job_id", "company_name", "title", "location", "description", "formatted_experience_level"]
df = pd.read_parquet(URL_0000, columns=cols)              # needs pyarrow
df = df.dropna(subset=["description"]).sample(5000, random_state=42)
```

## 3.2 Alternative or Complement: `lukebarousse/data_jobs`

| | |
|---|---|
| **Link** | https://hf.co/datasets/lukebarousse/data_jobs |
| **License** | **Apache-2.0** |
| **Size** | 785.7k rows, 17 columns, 75.3 MB Parquet (one file) |
| **Columns** | `job_title_short`, `job_title`, `job_location`, `job_via`, `job_schedule_type`, `job_work_from_home`, `job_posted_date`, `job_country`, `salary_year_avg`, `company_name`, **`job_skills`**, **`job_type_skills`** |
| **Limitation** | **No free-text description column**, so it cannot feed NLTK or spaCy text analysis on its own. Covers 2023 data-analytics roles only. |
| **Use it for** | (a) A ready-made **skill vocabulary** to seed spaCy's `PhraseMatcher` (`job_skills` holds lists of skill strings, and `job_type_skills` groups them by category, such as programming, cloud and libraries). (b) A **gold standard** to compare our extracted skills against. |

## 3.3 Secondary: Glassdoor Employee Reviews (for VADER)

| | |
|---|---|
| **Original** | Kaggle `davidgauthier/glassdoor-job-reviews`, https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews. It is "a large dataset of job reviews with textual features and numerical targets", mostly from the UK. |
| **Login-free copy** | Hugging Face `sohaibmalik/glassdoor_reviews`, https://hf.co/datasets/sohaibmalik/glassdoor_reviews. It has 838.6k rows, 18 columns and 135.2 MB of Parquet (one file). Tagged **Apache-2.0** on HF, but it looks like a re-upload of the Kaggle data, so cite the Kaggle original as well. |
| **Columns** | `firm`, `date_review`, `job_title`, `current`, `location`, `overall_rating` (1–5), `work_life_balance`, `culture_values`, `diversity_inclusion`, `career_opp`, `comp_benefits`, `senior_mgmt`, `recommend`, `ceo_approv`, `outlook`, **`headline`**, **`pros`**, **`cons`** |
| **Why it fits** | Short, opinionated text, which suits VADER. Star ratings give a **built-in evaluation target**: correlate VADER `compound` with `overall_rating`. The `firm` column lets us join to job postings by normalized company name. |

Parquet URL:

```
https://huggingface.co/datasets/sohaibmalik/glassdoor_reviews/resolve/refs%2Fconvert%2Fparquet/default/train/0000.parquet
```

**Join caveat:** company names differ between sources, for example "Amazon" vs. "Amazon.com Services LLC", and the Glassdoor data is UK-heavy while LinkedIn is US-heavy. Normalize names by lowercasing, stripping "inc", "llc", "ltd", "plc" and punctuation, and expect only a partial overlap. Show sentiment only for companies that match, or present it as a separate "Employer sentiment" tab.

## 3.4 Sampling Plan for the App

| Purpose | Rows | Reason |
|---------|------|--------|
| Job postings processed by spaCy at build time | **2,000–10,000** (start at 5,000) | Keeps the Netlify build to a few minutes. See [04-netlify-deployment.md](04-netlify-deployment.md). |
| Reviews scored by VADER | **20,000–50,000**, or only firms that match | VADER is very fast (pure Python lexicon), so this is cheap. |
| Fixed random seed | `random_state=42` | Reproducible charts and report numbers |

Optional filters: English-language postings only, US only via `location`, or a single industry or title family (for example titles containing "data", "engineer" or "nurse") to make the story sharper.

## 3.5 Attribution Text for the App Footer and Report

> Job postings: "LinkedIn Job Postings (2023–2024)" by Arsh Koneru et al., Kaggle, licensed CC BY-SA 4.0 (mirror: datastax/linkedin_job_listings on Hugging Face).
> Skill vocabulary: "data_jobs" by Luke Barousse, Hugging Face, Apache-2.0.
> Employee reviews: "Glassdoor Job Reviews" by David Gauthier, Kaggle (mirror: sohaibmalik/glassdoor_reviews on Hugging Face, Apache-2.0).

## 3.6 Other Options Considered

- Kaggle downloads need an account and an API token (`KAGGLE_USERNAME`/`KAGGLE_KEY`). This works in a build, but it adds a secret to manage. The HF mirrors avoid that.
- Commercial LinkedIn scrapes (Bright Data and similar) are paid. They are out of scope.

## Sources

- Kaggle LinkedIn Job Postings page (license, files, columns): https://www.kaggle.com/datasets/arshkon/linkedin-job-postings
- Scraper code: https://github.com/ArshKA/LinkedIn-Job-Scraper
- HF `datastax/linkedin_job_listings` (schema, size): https://hf.co/datasets/datastax/linkedin_job_listings
- HF `lukebarousse/data_jobs` (schema, license): https://hf.co/datasets/lukebarousse/data_jobs
- HF `sohaibmalik/glassdoor_reviews` (schema, license): https://hf.co/datasets/sohaibmalik/glassdoor_reviews
- Kaggle Glassdoor Job Reviews: https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews
