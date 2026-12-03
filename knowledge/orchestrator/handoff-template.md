# Delegation Brief Template

Source: the context rule in delegating-to-subagents.md (subagents do not see this conversation).

```
Task: <one sentence, verb first>
Why: <the user goal it serves>
Inputs: <files / JSON / schemas, by repo-relative path>
Output: <files to write, JSON contract name, acceptance check>
Constraints: Netlify-only; spaCy build-only; NLTK pinned 3.9.4; <task-specific>
Done when: <test command or check that passes>
Report back: summary ≤10 lines + changed paths + open questions
```

Routing cheatsheet:
| Question about… | Send to |
|-----------------|---------|
| tokens, stopwords, FreqDist, collocations, VADER | nltk-expert |
| entities, noun chunks, lemmas, matchers, displaCy | spacy-expert |
| loading/sampling/cleaning postings and reviews, skill vocabulary, JSON schemas | data-engineer |
| "Find Skills for Job Posting" in the browser, worker, nltk_data.zip | pyodide-engineer |
| page, charts, accessibility | frontend-viz |
| netlify.toml, build image, Python version, build time | netlify-engineer |
| tests, parity, metrics | qa-evaluator |
| README, report, attribution | docs-writer |
| agent or skill definitions, team process | meta-agent |
