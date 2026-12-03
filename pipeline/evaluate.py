"""Evaluation of the NLP outputs -> site/data/eval.json.

Plan: knowledge/qa-evaluator/nlp-evaluation.md.
- Skill extraction: precision/recall/F1 on 30 labeled posting excerpts for the
  spaCy SKILL ruler, the NLTK browser matcher and the dependency patterns.
- spaCy NER: precision/recall on 50 labeled excerpts + ORG vs. company_name rate.
- VADER: compound vs. Glassdoor overall_rating (Pearson, Spearman, 3-class).
- Collocations: Spearman correlation of PMI vs. LLR ranks of the top-100 bigrams
  (nltk.metrics.spearman, https://www.nltk.org/howto/collocations.html).

Gold labels (tests/fixtures/*_gold.jsonl) are AGENT-LABELED (the qa-evaluator
agent, blind to the extractors' output). They need a human spot-check and must
never be described as human-labeled.
"""

from __future__ import annotations

import json
import logging
from pathlib import Path

from nltk.metrics.spearman import ranks_from_sequence, spearman_correlation

import nlp_core

log = logging.getLogger(__name__)
ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "tests" / "fixtures"
LABELS_NOTE = (
    "Gold labels are agent-labeled (by the qa-evaluator agent, blind to the extractors), "
    "need a human spot-check, and are not human-labeled."
)


def r4(x: float) -> float:
    return round(float(x), 4)


def prf(tp: int, n_pred: int, n_gold: int) -> dict:
    p = tp / n_pred if n_pred else 0.0
    r = tp / n_gold if n_gold else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return {"precision": r4(p), "recall": r4(r), "f1": r4(f), "tp": tp, "n_pred": n_pred, "n_gold": n_gold}


def read_jsonl(path: Path) -> list[dict]:
    return [json.loads(ln) for ln in path.read_text(encoding="utf-8").splitlines() if ln.strip()]


# ---------------------------------------------------------------------------
# Skills
# ---------------------------------------------------------------------------
def skill_extractors(nlp, vocab: list[str], texts: list[str]) -> dict[str, list[set[str]]]:
    import spacy_stage

    out = {"spacy_skill_ruler": [], "nltk_mwe_matcher": [], "dependency_patterns": []}
    stop = nlp_core.load_stopwords()
    for text, doc in zip(texts, nlp.pipe([nlp_core.clean(t) for t in texts])):
        out["spacy_skill_ruler"].append({e.ent_id_ or e.text.lower() for e in doc.ents if e.label_ == "SKILL"})
        out["nltk_mwe_matcher"].append({s["skill"] for s in nlp_core.analyze(text, vocab)["skills"]})
        out["dependency_patterns"].append({c["skill"] for c in spacy_stage.context_skills(doc, stop)})
    out["union_all"] = [a | b | c for a, b, c in zip(*out.values())]
    return out


def eval_skills(nlp, vocab: list[str], gold_path: Path) -> dict:
    gold_rows = read_jsonl(gold_path)
    texts = [g["text"] for g in gold_rows]
    gold = [{nlp_core.skill_key(s) for s in g["skills"]} - {""} for g in gold_rows]
    vocab_keys = {nlp_core.skill_key(s) for s in vocab}
    n_gold = sum(len(g) for g in gold)
    gold_in_vocab = [g & vocab_keys for g in gold]
    results = {}
    for name, preds in skill_extractors(nlp, vocab, texts).items():
        pk = [{nlp_core.skill_key(s) for s in p} - {""} for p in preds]
        tp = sum(len(p & g) for p, g in zip(pk, gold))
        res = prf(tp, sum(len(p) for p in pk), n_gold)
        tpv = sum(len(p & g) for p, g in zip(pk, gold_in_vocab))
        res["recall_in_vocab"] = r4(tpv / max(1, sum(len(g) for g in gold_in_vocab)))
        results[name] = res
        if name == "nltk_mwe_matcher":
            nltk_sets = pk
        if name == "spacy_skill_ruler":
            spacy_sets = pk
    agree = sum(a == b for a, b in zip(nltk_sets, spacy_sets))
    return {
        "n_postings": len(gold_rows),
        "n_gold_skills": n_gold,
        "gold_in_vocab_share": r4(sum(len(g) for g in gold_in_vocab) / max(1, n_gold)),
        "matching": "exact match after nlp_core.skill_key normalization (lowercase tokens)",
        "extractors": results,
        "spacy_vs_nltk_identical_sets": r4(agree / max(1, len(gold_rows))),
    }


# ---------------------------------------------------------------------------
# NER
# ---------------------------------------------------------------------------
def _norm_ent(text: str) -> str:
    t = " ".join(text.split()).lower()
    return t[4:] if t.startswith("the ") else t


def eval_ner(nlp, vocab: list[str], gold_path: Path, org_company: dict) -> dict:
    gold_rows = read_jsonl(gold_path)
    skill_keys = {nlp_core.skill_key(s) for s in vocab}
    labels = ("ORG", "GPE", "LOC")
    counts = {lab: [0, 0, 0] for lab in labels}  # tp, pred, gold
    any_tp = any_pred = any_gold = 0
    errors: list[dict] = []
    docs = nlp.pipe([nlp_core.clean(g["text"]) for g in gold_rows])
    for g, doc in zip(gold_rows, docs):
        pred = {(_norm_ent(e.text), e.label_) for e in doc.ents
                if e.label_ in labels and nlp_core.skill_key(e.text) not in skill_keys}
        gold = {(_norm_ent(e["text"]), e["label"]) for e in g["ents"] if e["label"] in labels}
        for lab in labels:
            p = {x for x in pred if x[1] == lab}
            q = {x for x in gold if x[1] == lab}
            counts[lab][0] += len(p & q)
            counts[lab][1] += len(p)
            counts[lab][2] += len(q)
        span_p, span_g = {t for t, _ in pred}, {t for t, _ in gold}
        any_tp += len(span_p & span_g)
        any_pred += len(span_p)
        any_gold += len(span_g)
        for t, lab in sorted(pred - gold):
            if len(errors) < 15:
                gl = next((gl for gt, gl in gold if gt == t), None)
                errors.append({"text": t, "predicted": lab, "gold": gl or "not an entity"})
    tp = sum(c[0] for c in counts.values())
    return {
        "n_excerpts": len(gold_rows),
        "model": "en_core_web_sm 3.8.0 + SKILL EntityRuler before ner (production pipeline)",
        "per_label": {lab: prf(*counts[lab]) for lab in labels},
        "overall": prf(tp, sum(c[1] for c in counts.values()), sum(c[2] for c in counts.values())),
        "span_only_ignoring_label": prf(any_tp, any_pred, any_gold),
        "published_ents_f_ontonotes": 0.84,
        "org_matches_company_rate": org_company.get("org_matches_company_rate"),
        "org_matches_company_n": org_company.get("org_matches_company_n"),
        "error_examples": errors,
    }


# ---------------------------------------------------------------------------
# VADER
# ---------------------------------------------------------------------------
def _three_class(rating: int) -> str:
    return "negative" if rating <= 2 else "neutral" if rating == 3 else "positive"


def _vader_class(c: float) -> str:
    return "positive" if c >= 0.05 else "negative" if c <= -0.05 else "neutral"


def eval_vader(scored, sentiment: dict) -> dict:
    from scipy.stats import pearsonr, spearmanr

    y = scored["overall_rating"].astype(float)
    per_field = {}
    for col in ("compound", "headline", "pros", "cons"):
        per_field[col] = {"pearson": r4(pearsonr(scored[col], y)[0]), "spearman": r4(spearmanr(scored[col], y)[0])}
    classes = ["negative", "neutral", "positive"]
    gold = [_three_class(int(r)) for r in scored["overall_rating"]]
    pred = [_vader_class(c) for c in scored["compound"]]
    confusion = {g: {p: 0 for p in classes} for g in classes}
    for g, p in zip(gold, pred):
        confusion[g][p] += 1
    f1s = []
    for c in classes:
        tp = confusion[c][c]
        n_pred = sum(confusion[g][c] for g in classes)
        n_gold = sum(confusion[c].values())
        f1s.append(prf(tp, n_pred, n_gold)["f1"])
    acc = sum(g == p for g, p in zip(gold, pred)) / max(1, len(gold))
    return {
        "n_reviews": int(len(scored)),
        "text": "headline + pros + cons (joined)",
        "pearson": per_field["compound"]["pearson"],
        "spearman": per_field["compound"]["spearman"],
        "per_field": per_field,
        "mean_compound_by_rating": {str(d["rating"]): d["mean_compound"] for d in sentiment["by_rating"]},
        "three_class": {
            "mapping": "rating <=2 negative, 3 neutral, >=4 positive; VADER compound >= 0.05 positive, <= -0.05 negative",
            "accuracy": r4(acc),
            "macro_f1": r4(sum(f1s) / 3),
            "confusion_gold_rows_pred_cols": confusion,
        },
        "sanity_mean_pros_gt_0_gt_cons": bool(sentiment["by_field"]["pros"] > 0 > sentiment["by_field"]["cons"]),
        "mean_by_field": sentiment["by_field"],
        "join": sentiment["join"],
    }


# ---------------------------------------------------------------------------
# Collocations
# ---------------------------------------------------------------------------
def eval_collocations(colloc: dict, judgments_path: Path) -> dict:
    rows = colloc["bigrams"][:100]
    by_llr = [r["phrase"] for r in rows]
    by_pmi = [r["phrase"] for r in sorted(rows, key=lambda r: (-r["pmi"], r["phrase"]))]
    rho = spearman_correlation(ranks_from_sequence(by_llr), ranks_from_sequence(by_pmi)) if len(rows) > 1 else 0.0
    out = {"n_bigrams": len(rows), "spearman_pmi_vs_llr_top100": r4(rho), "min_freq": colloc["min_freq"]}
    if judgments_path.exists():
        judged = json.loads(judgments_path.read_text(encoding="utf-8"))
        top20 = by_llr[:20]
        known = [p for p in top20 if p in judged]
        good = sum(bool(judged[p]) for p in known)
        out["precision_at_20_llr"] = r4(good / len(known)) if known else None
        out["precision_at_20_judged"] = len(known)
        out["precision_at_20_note"] = "meaningful skill or job phrase (vs. boilerplate), agent-judged, needs human spot-check"
    return out


def run(scored, colloc: dict, vocab: list[str], sentiment: dict, entities: dict, n_postings: int, n_spacy: int) -> dict:
    import spacy_stage
    from load import SEED

    nlp = spacy_stage.load_nlp(vocab)
    out = {"library": "none", "labels_note": LABELS_NOTE, "seed": SEED,
           "sample": {"nltk_postings": n_postings, "spacy_postings": n_spacy, "reviews": int(len(scored))}}
    skills_gold = FIXTURES / "skills_gold.jsonl"
    ner_gold = FIXTURES / "ner_gold.jsonl"
    out["skills"] = eval_skills(nlp, vocab, skills_gold) if skills_gold.exists() else {"skipped": "no gold file"}
    out["ner"] = eval_ner(nlp, vocab, ner_gold, entities) if ner_gold.exists() else {"skipped": "no gold file"}
    out["vader"] = eval_vader(scored, sentiment)
    out["collocations"] = eval_collocations(colloc, FIXTURES / "collocation_judgments.json")
    return out
