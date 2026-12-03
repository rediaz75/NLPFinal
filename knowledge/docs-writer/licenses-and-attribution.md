# Licenses and Attribution

| Item | License | Source |
|------|---------|--------|
| **Primary:** LinkedIn Job Postings 2023–2024 (Kaggle `arshkon/linkedin-job-postings`, by Arsh Koneru et al.) | **CC BY-SA 4.0** | https://www.kaggle.com/datasets/arshkon/linkedin-job-postings (mirror: https://hf.co/datasets/datastax/linkedin_job_listings) |
| Skill vocabulary seed: `lukebarousse/data_jobs` (Luke Barousse) | Apache-2.0 | https://hf.co/datasets/lukebarousse/data_jobs |
| **Secondary:** Glassdoor reviews (HF mirror `sohaibmalik/glassdoor_reviews`) | Apache-2.0 tag on Hugging Face | https://hf.co/datasets/sohaibmalik/glassdoor_reviews |
| Original Kaggle "Glassdoor Job Reviews" (David Gauthier) | See the Kaggle page | https://www.kaggle.com/datasets/davidgauthier/glassdoor-job-reviews |
| NLTK | Apache License 2.0 | https://www.nltk.org/ (and https://github.com/nltk/nltk/blob/develop/LICENSE.txt) |
| VADER (in NLTK) | Cite Hutto & Gilbert (2014) | https://www.nltk.org/api/nltk.sentiment.vader.html |
| spaCy | MIT | https://github.com/explosion/spaCy/blob/master/LICENSE |
| `en_core_web_sm` | MIT (trained on OntoNotes 5, WordNet 3.0, ClearNLP rules) | https://spacy.io/models/en#en_core_web_sm |
| Pyodide | MPL-2.0 | https://github.com/pyodide/pyodide/blob/main/LICENSE |
| Chart.js | MIT | https://www.chartjs.org/docs/latest/ |

## Apache-2.0 obligations (for the reviews mirror, data_jobs and NLTK)
Source: https://www.apache.org/licenses/LICENSE-2.0
- Give recipients a copy of the license, keep attribution notices, and state significant changes. Our derived JSON statistics should credit the source and say "sampled and aggregated".

## CC BY-SA 4.0 obligations (job postings: applies to us)
Source: https://creativecommons.org/licenses/by-sa/4.0/
- **Attribution:** credit the creator, link to the license, and indicate the changes (we sampled, cleaned and aggregated).
- **ShareAlike:** our derived data (`site/data/*.json`, including the description excerpts in `samples.json`) must be distributed under CC BY-SA 4.0. Say so in the footer, on the Resources page and in the README.
- Keep description excerpts short and few (about 20, ≤ 1,500 characters each). Never republish the full dataset.

## Footer text (use verbatim)
> Job postings: "LinkedIn Job Postings (2023–2024)" by Arsh Koneru et al., Kaggle, CC BY-SA 4.0 (mirror: datastax/linkedin_job_listings on Hugging Face). Sampled and aggregated; derived data in this app is shared under CC BY-SA 4.0.
> Employer reviews: "Glassdoor Job Reviews" by David Gauthier (Kaggle), via the Hugging Face mirror sohaibmalik/glassdoor_reviews (Apache-2.0). Used for sentiment only.
> Skill vocabulary seed: "data_jobs" by Luke Barousse, Hugging Face, Apache-2.0.
> NLP: NLTK (Apache-2.0) with VADER (Hutto & Gilbert, 2014); spaCy and en_core_web_sm (MIT). Browser Python: Pyodide (MPL-2.0). Charts: Chart.js (MIT).

## VADER citation
Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. Eighth International Conference on Weblogs and Social Media (ICWSM-14). Ann Arbor, MI, June 2014.
