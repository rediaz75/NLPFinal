---
name: text-normalization
description: "Clean and normalize job-posting text (and review text for sentiment) and metadata (whitespace, unicode, HTML remnants, casing, company/location/title normalization) before NLP. Use when preparing text for NLTK/spaCy or grouping by company, location or job title."
---
# Text Normalization

Read first: `../../../knowledge/data-engineer/postings-dataset.md`, `reviews-dataset.md`.

## Text (shared in `nlp_core.clean`)
1. `unicodedata.normalize("NFKC", s)`; strip HTML tags/entities (`html.unescape`, `re.sub(r"<[^>]+>", " ", s)`); replace `\r\n`, tabs, bullets (•·▪) with spaces; collapse whitespace.
2. Strip URLs/emails (`re.sub(r"https?://\S+|\S+@\S+", " ", s)`).
3. **Keep case and punctuation** for spaCy (and VADER on reviews). Lowercase only inside the counting tokenizer.
4. Same function in build and browser (parity!).

## Metadata
- Company (`company_name`, and review `firm` for the join): lowercase, strip suffixes (inc, ltd, plc, llc, group, uk), punctuation; keep a display name (most common original form).
- Location: trim, dedupe repeated parts, map "United States" and blanks to "United States (unspecified)"; keep "City, ST" form.
- Job title: lowercase for grouping; drop seniority prefixes (senior, sr., junior, lead) and level suffixes (I, II, III) for grouping only; bucket titles with < 20 postings as "Other".
