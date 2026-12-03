"""Every site/data/*.json validates against pipeline/schemas/ and fits the budget."""

import json
from pathlib import Path

import jsonschema
import pytest

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "site" / "data"
SCHEMAS = ROOT / "pipeline" / "schemas"
FILES = sorted(p.stem for p in SCHEMAS.glob("*.schema.json"))
LIBS = {"nltk", "spacy", "spacy+nltk", "none"}


def test_every_schema_has_data_and_vice_versa():
    stems = {p.name.removesuffix(".schema.json") for p in SCHEMAS.glob("*.schema.json")}
    assert stems == {p.stem for p in DATA.glob("*.json")}


@pytest.mark.parametrize("name", [f.removesuffix(".schema") for f in FILES])
def test_validates(name):
    schema = json.loads((SCHEMAS / f"{name}.schema.json").read_text())
    jsonschema.Draft202012Validator.check_schema(schema)
    path = DATA / f"{name}.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    jsonschema.Draft202012Validator(schema).validate(data)
    assert path.stat().st_size < 1_000_000
    assert data["library"] in LIBS


def test_no_person_entities_published():
    ents = json.loads((DATA / "entities.json").read_text())
    assert "PERSON" not in ents
    samples = json.loads((DATA / "samples.json").read_text())["samples"]
    assert all(e["label"] != "PERSON" for s in samples for e in s["ents"])


def test_eval_labels_are_marked_agent_labeled():
    ev = json.loads((DATA / "eval.json").read_text())
    note = ev["labels_note"].lower()
    assert "agent-labeled" in note and "human spot-check" in note and "not human-labeled" in note
