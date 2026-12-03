# UI for "Find Skills for Job Posting"

Source: https://pyodide.org/en/stable/usage/webworker.html (worker pattern). See knowledge/pyodide-engineer for the worker internals.

> "a worker cannot directly manipulate the DOM."

So the UI sends text to the worker and renders whatever JSON comes back.

## What the user does
1. Finds a job posting anywhere.
2. Copies the **job description text**.
3. Pastes it into the field.
4. Clicks **Find skills**.

The app does **not** accept or fetch URLs. Fetching from the browser is blocked by CORS, and job sites block scraping. The pasted text never leaves the browser.

```js
import { asyncRun } from "./workerApi.mjs";   // pyodide-engineer owns this module
const { result, error } = await asyncRun({ text });   // worker runs nlp_core.analyze(text, SKILL_VOCAB)
```

## Field and copy
- Section heading: **Find Skills for Job Posting**
- `<label for="posting">Paste the job description text</label>` and `<textarea id="posting" maxlength="20000">`.
- Placeholder: "Paste the full job description here (not a link)."
- Character counter. If the input starts with `http`, show: "Links can't be read. Open the posting, copy the description text and paste it here."
- Badge: **NLTK (in your browser)**. Note: "Skills are matched with NLTK against our skills list. spaCy results (entities, noun phrases) are shown for the dataset only, because spaCy can't run in the browser."

## States to design
| State | UI |
|-------|----|
| Not started | Field + "Find skills" button. A note says Python loads on first use (a few MB). |
| Loading | Progress text: "Loading Python… → Loading NLTK… → Ready" (`aria-live`) |
| Running | Button disabled, spinner. The page must not freeze (the worker guarantees this). |
| Done | **Skills found** (chips with counts, multi-word skills first), top words, top two-word phrases, word count. Optional: "Most requested skills in our dataset that this posting does not mention" (compare with `skills.json`). |
| Empty result | "No skills from our list were found. Here are the most frequent words instead." |
| Error | Inline message + "Try again". Never a blank panel. |
