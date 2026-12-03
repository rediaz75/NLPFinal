"""spaCy build stage (never runs in the browser: spaCy is not in Pyodide).

en_core_web_sm 3.8.0 over a subset of postings, in one ``nlp.pipe`` pass:
- SKILL entities from an EntityRuler placed before ``ner`` (so "Python" and "AWS"
  become SKILL, not ORG), counted per posting with NLTK FreqDist;
- skills in context: "experience with X", "proficient in X", "knowledge of X"
  dependency patterns, expanded with conjuncts, tagged required/preferred;
- ORG/GPE/LOC entities (PERSON is never output);
- lemmatized noun chunks counted with NLTK FreqDist;
- displaCy manual-format samples for entity highlighting.

Sources:
- https://spacy.io/models/en#en_core_web_sm
- https://spacy.io/usage/processing-pipelines
- https://spacy.io/usage/rule-based-matching (EntityRuler, phrase_matcher_attr)
- https://spacy.io/usage/linguistic-features (ents, noun_chunks, lemmas, deps)
- https://spacy.io/usage/visualizers (manual format)
"""

from __future__ import annotations

import logging
import re
from collections import Counter
from collections.abc import Iterable
from dataclasses import dataclass, field

from nltk.probability import FreqDist

import nlp_core
from load import company_key

log = logging.getLogger(__name__)

MODEL = "en_core_web_sm"
ENT_LABELS = ("ORG", "GPE", "LOC")
CONTEXT_HEADS = {
    "experience", "proficiency", "knowledge", "familiarity", "expertise",
    "proficient", "skilled", "experienced", "familiar", "fluent", "fluency", "background",
}
CONTEXT_PREPS = {"with", "in", "of"}
PREFERRED_CUES = re.compile(r"\b(prefer\w*|nice to have|a plus|bonus|desired|desirable|ideally|advantage)\b", re.I)
REQUIRED_CUES = re.compile(r"\b(requir\w*|must|minimum|mandatory|essential)\b", re.I)
FILLER = {
    "strong", "excellent", "good", "great", "proven", "solid", "effective", "exceptional",
    "outstanding", "demonstrated", "superior", "relevant", "various", "other", "new",
    "basic", "advanced", "working", "general", "related", "previous", "prior", "able",
}
JOB_TITLE_HEADS = [
    "engineer", "analyst", "manager", "developer", "scientist", "nurse", "designer",
    "technician", "specialist", "coordinator", "assistant", "director", "consultant",
    "representative", "associate", "administrator", "accountant", "supervisor",
]
PHONE = re.compile(r"\(?\b\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{4}\b")


def r4(x: float) -> float:
    return round(float(x), 4)


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------
def skill_patterns(nlp, vocab: list[str]) -> list[dict]:
    """SKILL token patterns: LOWER per token, ORTH for case-sensitive "R"/"C".

    Token patterns (not phrase patterns) because the EntityRuler runs phrase
    patterns through the whole loaded pipeline (spaCy warning W012), which is slow.
    """
    pats = []
    for skill in vocab:
        if skill in nlp_core.CASE_SENSITIVE_SKILLS:
            pattern = [{"ORTH": skill}]
        else:
            pattern = [{"LOWER": t.lower_} for t in nlp.make_doc(skill)]
        pats.append({"label": "SKILL", "pattern": pattern, "id": skill})
    return pats


def job_title_pattern() -> dict:
    return {
        "label": "JOB_TITLE",
        "pattern": [
            {"LOWER": {"IN": ["senior", "junior", "lead", "sr", "principal", "staff"]}, "OP": "?"},
            {"POS": "PROPN", "OP": "*"},
            {"LOWER": {"IN": JOB_TITLE_HEADS}},
        ],
    }


def load_nlp(vocab: list[str]):
    import spacy

    nlp = spacy.load(MODEL, exclude=["senter"])
    # SKILL before ner, so "Python"/"AWS" become SKILL, not ORG.
    ruler = nlp.add_pipe("entity_ruler", name="skill_ruler", before="ner", config={"validate": True})
    ruler.add_patterns(skill_patterns(nlp, vocab))
    # JOB_TITLE after ner and without overwriting, so "Senior Python Developer"
    # never swallows the SKILL "Python".
    titles = nlp.add_pipe("entity_ruler", name="title_ruler", after="ner", config={"validate": True})
    titles.add_patterns([job_title_pattern()])
    return nlp


# ---------------------------------------------------------------------------
# Per-document extraction
# ---------------------------------------------------------------------------
@dataclass
class DocResult:
    skills: set[str] = field(default_factory=set)
    context: list[dict] = field(default_factory=list)
    ents: list[tuple[str, str]] = field(default_factory=list)
    chunks: list[str] = field(default_factory=list)
    titles: list[str] = field(default_factory=list)


def _skill_of(token) -> str | None:
    if token.ent_type_ == "SKILL":
        return token.ent_id_ or token.text.lower()
    return None


def _phrase(token, chunk_of: dict) -> str:
    """Skill id if the token is a SKILL entity, else its cleaned noun chunk."""
    sk = _skill_of(token)
    if sk:
        return sk
    chunk = chunk_of.get(token.i)
    toks = list(chunk) if chunk is not None else [token]
    words = [t.lemma_.lower() for t in toks if t.pos_ not in {"DET", "PRON", "PUNCT"} and t.lower_ not in FILLER]
    return " ".join(w for w in words if w.strip())


def _items(pobj) -> list:
    """The pobj plus every coordinated item (conjuncts and appositions)."""
    seen, stack, out = set(), [pobj], []
    while stack:
        t = stack.pop()
        if t.i in seen:
            continue
        seen.add(t.i)
        out.append(t)
        stack.extend(c for c in t.children if c.dep_ in {"conj", "appos"})
        stack.extend(t.conjuncts)
    return sorted(out, key=lambda t: t.i)


def requirement(sent_text: str) -> str:
    if PREFERRED_CUES.search(sent_text):
        return "preferred"
    if REQUIRED_CUES.search(sent_text):
        return "required"
    return "unspecified"


def context_skills(doc, stop: frozenset[str] = frozenset()) -> list[dict]:
    chunk_of = {t.i: c for c in doc.noun_chunks for t in c}
    found = []
    for tok in doc:
        if tok.lemma_.lower() not in CONTEXT_HEADS and tok.lower_ not in CONTEXT_HEADS:
            continue
        for prep in tok.children:
            if prep.dep_ != "prep" or prep.lower_ not in CONTEXT_PREPS:
                continue
            for pobj in (c for c in prep.children if c.dep_ == "pobj"):
                req = requirement(tok.sent.text)
                for item in _items(pobj):
                    phrase = _phrase(item, chunk_of)
                    in_vocab = _skill_of(item) is not None  # vocabulary skills are never stop-filtered
                    if phrase and len(phrase) > 1 and (in_vocab or not mostly_stopwords(phrase.split(), stop)):
                        found.append({
                            "skill": phrase,
                            "in_vocab": in_vocab,
                            "requirement": req,
                            "pattern": f"{tok.lower_} {prep.lower_} X",
                            "sentence": tok.sent.text.strip(),
                        })
    return found


def mostly_stopwords(words: list[str], stop: frozenset[str]) -> bool:
    """True if more than half of the words are stock or domain stopwords."""
    return sum(w.lower() in stop for w in words) * 2 > len(words)


def clean_chunk(chunk, stop: frozenset[str]) -> str:
    toks = [t for t in chunk if t.pos_ not in {"DET", "PRON", "PUNCT", "NUM", "PART"} and t.lower_ not in FILLER]
    while toks and (toks[0].is_stop or toks[0].pos_ in {"ADP", "CCONJ"}):
        toks = toks[1:]
    words = [t.lemma_.lower() if t.ent_type_ != "SKILL" else t.lower_ for t in toks]
    words = [w for w in words if re.search(r"[a-z]", w)]
    if not 2 <= len(words) <= 4 or mostly_stopwords(words, stop):
        return ""
    return " ".join(words)


def extract(doc, skill_keys: set[str], stop: frozenset[str] | None = None) -> DocResult:
    stop = nlp_core.load_stopwords() if stop is None else stop
    res = DocResult()
    for ent in doc.ents:
        if ent.label_ == "SKILL":
            res.skills.add(ent.ent_id_ or ent.text.lower())
        elif ent.label_ == "JOB_TITLE":
            res.titles.append(ent.text)
        elif ent.label_ in ENT_LABELS:
            text = " ".join(ent.text.split())
            if len(text) > 1 and nlp_core.skill_key(text) not in skill_keys:
                res.ents.append((text, ent.label_))
    res.context = context_skills(doc, stop)
    res.chunks = [c for c in (clean_chunk(ch, stop) for ch in doc.noun_chunks) if c]
    return res


def run_docs(nlp, texts: Iterable[tuple[str, dict]], batch_size: int = 256):
    """Yield (doc, ctx) with nlp.pipe(as_tuples=True); n_process=1 on Netlify."""
    yield from nlp.pipe(texts, as_tuples=True, batch_size=batch_size, n_process=1)


# ---------------------------------------------------------------------------
# displaCy manual-format samples (PERSON names and phone numbers masked)
# ---------------------------------------------------------------------------
def sample_record(doc, ctx: dict, skill_keys: set[str], max_chars: int = 1500) -> dict | None:
    pieces, ents, pos = [], [], 0
    out_len = 0
    for ent in doc.ents:
        if ent.end_char > max_chars:
            break
        label = ent.label_
        if label not in {"ORG", "GPE", "LOC", "SKILL", "PERSON"}:
            continue
        if label in ENT_LABELS and nlp_core.skill_key(ent.text) in skill_keys:
            continue
        before = doc.text[pos:ent.start_char]
        pieces.append(before)
        out_len += len(before)
        if label == "PERSON":
            pieces.append("[name]")
            out_len += 6
        else:
            ents.append({"start": out_len, "end": out_len + len(ent.text), "label": label})
            pieces.append(ent.text)
            out_len += len(ent.text)
        pos = ent.end_char
    cut = max_chars
    tail = doc.text[pos:cut]
    space = tail.rfind(" ")
    if len(doc.text) > cut and space > 0:
        tail = tail[:space] + " …"
    text = "".join(pieces) + tail
    masked = PHONE.sub("[phone]", text)
    if masked != text or len(ents) < 3 or not any(e["label"] != "SKILL" for e in ents):
        return None  # skip excerpts with phone numbers (offsets would move) or few entities
    return {"job_id": ctx["job_id"], "title": ctx["title"], "company": ctx["company"], "text": text, "ents": ents}


# ---------------------------------------------------------------------------
# Stage
# ---------------------------------------------------------------------------
def run(posts, vocab: list[str], max_chars: int = 5000, n_samples: int = 20, batch_size: int = 256) -> dict:
    nlp = load_nlp(vocab)
    skill_keys = {nlp_core.skill_key(s) for s in vocab}
    stop = nlp_core.load_stopwords()
    texts = (
        (nlp_core.clean(row.description)[:max_chars],
         {"job_id": row.job_id, "title": row.title, "company": row.company_name,
          "company_key": row.company_key, "title_key": row.title_key})
        for row in posts.itertuples(index=False)
    )
    skill_sets, contexts, ent_fd, chunk_fd, chunk_df = [], [], Counter(), FreqDist(), FreqDist()
    samples, org_hit, with_company, title_hit = [], 0, 0, 0
    for doc, ctx in run_docs(nlp, texts, batch_size):
        res = extract(doc, skill_keys, stop)
        skill_sets.append(res.skills)
        contexts.extend(res.context)
        ent_fd.update(res.ents)
        chunk_fd.update(res.chunks)
        chunk_df.update(set(res.chunks))
        if ctx["company_key"]:
            with_company += 1
            orgs = {company_key(t) for t, lab in res.ents if lab == "ORG"}
            org_hit += ctx["company_key"] in orgs
        if ctx["title_key"] and any(t.lower() in ctx["title_key"] or ctx["title_key"] in t.lower() for t in res.titles):
            title_hit += 1
        if len(samples) < n_samples:
            rec = sample_record(doc, ctx, skill_keys)
            if rec:
                samples.append(rec)
    n = len(skill_sets)
    return {
        "skill_sets": skill_sets,
        "skills": skills_json(skill_sets),
        "skills_in_context": context_json(contexts, n),
        "entities": entities_json(ent_fd, n, org_hit, with_company, title_hit),
        "noun_chunks": chunks_json(chunk_fd, chunk_df, n),
        "samples": {"library": "spacy", "format": "displaCy manual (character offsets)", "samples": samples},
    }


def skills_json(skill_sets: list[set[str]], top: int = 200) -> dict:
    df = FreqDist(s for st in skill_sets for s in st)  # postings per skill
    n = max(len(skill_sets), 1)
    items = sorted(df.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    return {
        "library": "spacy+nltk",
        "method": "spaCy EntityRuler SKILL (before ner), postings counted with NLTK FreqDist",
        "n_postings": len(skill_sets),
        "skills": [{"skill": s, "postings": c, "share": r4(c / n)} for s, c in items],
    }


def context_json(contexts: list[dict], n_postings: int, top: int = 200) -> dict:
    by_skill: dict[str, dict] = {}
    for c in contexts:
        d = by_skill.setdefault(c["skill"], {"skill": c["skill"], "count": 0, "required": 0,
                                             "preferred": 0, "in_vocab": c["in_vocab"], "example": ""})
        d["count"] += 1
        if c["requirement"] in ("required", "preferred"):
            d[c["requirement"]] += 1
        if not d["example"] or (len(c["sentence"]) < len(d["example"]) and len(c["sentence"]) > 30):
            d["example"] = c["sentence"][:240]
    items = sorted(by_skill.values(), key=lambda d: (-d["count"], d["skill"]))[:top]
    return {
        "library": "spacy",
        "method": "dependency patterns: {experience, proficiency, knowledge, ...} -prep(with/in/of)-> pobj + conjuncts",
        "n_postings": n_postings,
        "skills": items,
    }


def entities_json(ent_fd: Counter, n: int, org_hit: int, with_company: int, title_hit: int, top: int = 100) -> dict:
    out = {"library": "spacy", "n_postings": n}
    for label in ENT_LABELS:
        items = sorted(((t, c) for (t, lab), c in ent_fd.items() if lab == label), key=lambda kv: (-kv[1], kv[0]))
        out[label] = [{"text": t, "count": c} for t, c in items[:top]]
    out["org_matches_company_rate"] = r4(org_hit / with_company) if with_company else 0.0
    out["org_matches_company_n"] = with_company
    out["job_title_match_rate"] = r4(title_hit / n) if n else 0.0
    out["note"] = "PERSON entities are never output; ORG entities that are skills are filtered out."
    return out


def chunks_json(chunk_fd: FreqDist, chunk_df: FreqDist, n: int, top: int = 200) -> dict:
    items = sorted(chunk_fd.items(), key=lambda kv: (-kv[1], kv[0]))[:top]
    return {
        "library": "spacy+nltk",
        "method": "spaCy noun_chunks, lemmatized and cleaned, counted with NLTK FreqDist",
        "n_postings": n,
        "chunks": [{"phrase": p, "count": c, "postings": chunk_df[p]} for p, c in items],
    }
