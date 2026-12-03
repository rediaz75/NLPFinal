# VADER Sentiment (nltk.sentiment.vader)

Source: https://www.nltk.org/api/nltk.sentiment.vader.html

Citation required by the docs:
> Hutto, C.J. & Gilbert, E.E. (2014). VADER: A Parsimonious Rule-based Model for Sentiment Analysis of Social Media Text. Eighth International Conference on Weblogs and Social Media (ICWSM-14). Ann Arbor, MI, June 2014.

## API
```python
from nltk.sentiment.vader import SentimentIntensityAnalyzer   # also: from nltk.sentiment import ...
sia = SentimentIntensityAnalyzer()   # default lexicon_file='sentiment/vader_lexicon.zip/vader_lexicon/vader_lexicon.txt'
sia.polarity_scores("Great culture, but the hours are NOT good!!")
# -> {'neg': ..., 'neu': ..., 'pos': ..., 'compound': ...}
```
- `polarity_scores(text)`: "Return a float for sentiment strength based on the input text. Positive values are positive valence, negative value are negative valence." It returns a dict with `neg`, `neu`, `pos` and the normalized `compound` score.
- Note from the docs: "Hashtags are not taken into consideration (e.g. #BAD is neutral)". Strip `#` first if hashtags matter.
- The lexicon file comes from the `vader_lexicon` data package (see [data-downloads.md](data-downloads.md)).

## How the rules work (`VaderConstants`, listed on the API page)
| Constant | Value / role |
|----------|--------------|
| `B_INCR` / `B_DECR` | ±0.293: booster words such as "extremely", "very" (+) and "barely", "slightly" (−) from `BOOSTER_DICT` |
| `C_INCR` | 0.733: extra emphasis for ALL-CAPS words when only some words are capitalized (`allcap_differential`) |
| `N_SCALAR` | −0.74: applied when a negation word from `NEGATE` precedes a sentiment word ("not", "never", "isn't", "without", …) |
| `NEGATE` | List of negation tokens. **Keep these: do not stopword-filter before VADER.** |
| `PUNC_LIST` | Punctuation that adds emphasis ("!", "!!", "?!?") |
| `SPECIAL_CASE_IDIOMS` | e.g. "the bomb" (+3), "kiss of death" (−1.5) |
| `normalize(score, alpha=15)` | Normalizes the summed valence to [−1, 1]: this is `compound` |

## Project usage
- VADER runs **only on the secondary Glassdoor reviews dataset**, at build time. It gives employer sentiment per company, joined to postings on a normalized company name. It is **not** used on job postings: job ads are uniformly upbeat (docs/01-nltk.md §1.5).
- Score `headline`, `pros` and `cons` separately for each review. Also score `headline + pros + cons` combined.
- Common thresholds from the VADER authors: compound ≥ 0.05 positive, ≤ −0.05 negative, otherwise neutral.
- Evaluation: correlate mean compound with `overall_rating` (1–5). Expect `pros` to skew positive and `cons` to skew negative. That is a good sanity check.
- The browser feature ("Find Skills for Job Posting") does **not** use VADER, so `vader_lexicon` is not shipped to the browser.
