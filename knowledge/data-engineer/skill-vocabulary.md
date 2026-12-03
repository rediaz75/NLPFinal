# Skill Vocabulary

Sources:
- `lukebarousse/data_jobs` (Apache-2.0): its `job_skills` column holds lists of skill strings, and `job_type_skills` groups them by category. https://hf.co/datasets/lukebarousse/data_jobs. It covers data/tech roles only.
- Project research: [../../docs/02-spacy.md](../../docs/02-spacy.md) §2.6, [../../docs/03-dataset.md](../../docs/03-dataset.md) §3.2.

The app needs one skills list. The build turns it into two outputs:
1. spaCy `PhraseMatcher`/`EntityRuler` patterns with the label `SKILL`, used at build time;
2. `site/data/skill_vocab.json`, a flat list that the browser's NLTK `MWETokenizer` matches against in "Find Skills for Job Posting".

## How to build `pipeline/patterns/skills.txt`
Use one skill per line, lowercase, with multi-word skills allowed.
1. Seed it with the unique `job_skills` values from `data_jobs` (tech/data skills such as python, sql, power bi, aws).
2. Add general skills, because the postings cover all industries. Examples: customer service, communication, project management, leadership, sales, microsoft excel, scheduling, patient care, budgeting, problem solving.
3. Run the NLTK collocation pass on the postings sample. Have a human review the top LLR bigrams and add the real skills.
4. Keep ambiguous short tokens (`r`, `go`, `c`) only in their case-sensitive form (`R`, `Go`, `C`), and match them on `ORTH`, not `LOWER`.

Record the vocabulary size and sources in `meta.json`. Credit `data_jobs` (Apache-2.0) in the footer.
