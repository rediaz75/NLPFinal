---
name: text-normalization
description: "Clean and normalize review text and metadata (whitespace, unicode, HTML remnants, casing, company/location/title normalization) before NLP. Use when preparing text for NLTK/spaCy or grouping by firm, location or job title."
---
# Text Normalization

Read first: `../../../knowledge/data-engineer/review-dataset.md`.

## Text (shared in `nlp_core.clean`)
1. `unicodedata.normalize("NFKC", s)`; replace `\r\n`, tabs, bullets (•·▪) with spaces; collapse whitespace.
2. Strip URLs/emails (`re.sub(r"https?://\S+|\S+@\S+", " ", s)`).
3. **Keep case and punctuation** for VADER and spaCy. Lowercase only inside the counting tokenizer.
4. Same function in build and browser (parity!).

## Metadata
- Firm: lowercase, strip suffixes (inc, ltd, plc, llc, group, uk), punctuation; keep a display name (most common original form).
- Location: split on commas, dedupe repeated parts ("London, England, England" → "London, England"); blank → "Unknown".
- Job title: strip "Anonymous Employee"/blank → "Unknown"; drop seniority prefixes for grouping only; bucket titles with < 20 reviews as "Other".
