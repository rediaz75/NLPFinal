"""Tests for the spaCy build stage (pipeline/spacy_stage.py). spaCy is build-only."""

import nlp_core
import spacy_stage


def _doc(nlp, text):
    return nlp(nlp_core.clean(text))


def test_ruler_runs_before_ner(nlp):
    names = nlp.pipe_names
    assert names.index("skill_ruler") < names.index("ner") < names.index("title_ruler")


def test_job_title_never_swallows_a_skill(nlp):
    doc = _doc(nlp, "We are hiring a Senior Python Developer.")
    assert "Python" in {e.text for e in doc.ents if e.label_ == "SKILL"}


def test_skill_beats_org_for_tools(nlp):
    doc = _doc(nlp, "Proficient in Python, SQL and Tableau; AWS and Power BI experience.")
    labels = {e.text: e.label_ for e in doc.ents}
    for tool in ("Python", "SQL", "Tableau", "AWS", "Power BI"):
        assert labels.get(tool) == "SKILL", (tool, labels)


def test_case_sensitive_R(nlp):
    doc = _doc(nlp, "Experience with R and SAS. Our r&d team grows.")
    assert "R" in {e.ent_id_ for e in doc.ents if e.label_ == "SKILL"}


def test_context_skills_expand_conjuncts(nlp):
    # en_core_web_sm misparses "Experience with Python, SQL and Tableau is required."
    # (SQL becomes the subject); that is a model finding, so use a sentence it parses.
    doc = _doc(nlp, "You must have experience with Python, SQL and Tableau.")
    found = spacy_stage.context_skills(doc, nlp_core.load_stopwords())
    assert {"python", "sql", "tableau"} <= {f["skill"] for f in found}
    assert {f["requirement"] for f in found} == {"required"}


def test_requirement_cues():
    assert spacy_stage.requirement("Knowledge of HIPAA preferred.") == "preferred"
    assert spacy_stage.requirement("A degree is a plus.") == "preferred"
    assert spacy_stage.requirement("Must have a CDL.") == "required"
    assert spacy_stage.requirement("You will use Excel.") == "unspecified"


def test_extract_filters_skill_orgs_and_never_person(nlp, vocab):
    keys = {nlp_core.skill_key(s) for s in vocab}
    doc = _doc(nlp, "John Smith at Google in Chicago uses Salesforce and Excel. Travel across North America.")
    res = spacy_stage.extract(doc, keys)
    labels = {lab for _, lab in res.ents}
    assert "PERSON" not in labels
    assert not any(nlp_core.skill_key(t) in keys for t, _ in res.ents)
    assert ("Chicago", "GPE") in res.ents


def test_noun_chunks_are_lemmatized_and_cleaned(nlp):
    doc = _doc(nlp, "We use strong relational databases and the data visualization tools.")
    chunks = [spacy_stage.clean_chunk(c, nlp_core.load_stopwords()) for c in doc.noun_chunks]
    assert "relational database" in chunks and "data visualization tool" in chunks
    assert all(not c.startswith(("the ", "strong ", "we")) for c in chunks)


def test_sample_record_masks_people_and_uses_char_offsets(nlp, vocab):
    keys = {nlp_core.skill_key(s) for s in vocab}
    # en_core_web_sm tags "John Smith" as PERSON (it misses "Jane Doe": a model limit).
    text = ("Contact John Smith about this role at Microsoft in Seattle, Washington. "
            "You need Python, SQL and Excel skills.")
    doc = _doc(nlp, text)
    rec = spacy_stage.sample_record(doc, {"job_id": "1", "title": "t", "company": "c"}, keys)
    assert rec is not None
    assert "John Smith" not in rec["text"] and "[name]" in rec["text"]
    for e in rec["ents"]:
        assert e["label"] in {"ORG", "GPE", "LOC", "SKILL"}
        assert rec["text"][e["start"]:e["end"]].strip() == rec["text"][e["start"]:e["end"]]
    assert any(rec["text"][e["start"]:e["end"]] == "Python" and e["label"] == "SKILL" for e in rec["ents"])
