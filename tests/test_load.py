"""Tests for loading helpers and metadata normalization (pipeline/load.py)."""

import pandas as pd
import pytest

import load


@pytest.mark.parametrize(
    "a,b",
    [
        ("McDonald-s", "McDonald's"),
        ("J-P-Morgan", "J.P. Morgan"),
        ("Deloitte", "Deloitte LLP"),
        ("IBM", "IBM Corporation"),
        ("The Home Depot", "Home Depot, Inc."),
    ],
)
def test_company_key_joins_glassdoor_and_linkedin_names(a, b):
    assert load.company_key(a) == load.company_key(b) != ""


def test_company_key_empty():
    assert load.company_key(None) == "" and load.company_key("") == ""


def test_normalize_location():
    assert load.normalize_location("United States") == "United States (unspecified)"
    assert load.normalize_location(None) == "United States (unspecified)"
    assert load.normalize_location("Austin, TX, TX") == "Austin, TX"


@pytest.mark.parametrize(
    "title,key",
    [
        ("Senior Software Engineer II", "software engineer"),
        ("Registered Nurse - RN - LTAC", "registered nurse"),
        ("Data Analyst (Remote)", "data analyst"),
        ("LICENSED PRACTICAL NURSE - ROWAN COUNTY", "licensed practical nurse"),
    ],
)
def test_title_key(title, key):
    assert load.title_key(title) == key


def test_sample_postings_is_seeded_and_deduplicated():
    df = pd.DataFrame({
        "job_id": range(8), "company_name": ["A"] * 8, "title": ["t"] * 8, "location": ["X, Y"] * 8,
        "description": ["a description that is long enough to keep, number %d, for the test" % (i % 6) for i in range(8)],
        "skills_desc": [None] * 8,
    })
    c1, c2 = {}, {}
    a = load.sample_postings(df.copy(), 4, c1)
    b = load.sample_postings(df.copy(), 4, c2)
    assert list(a.job_id) == list(b.job_id) and len(a) == 4
    assert c1["postings_deduplicated"] == 6


def test_sample_reviews_prefers_matched_companies():
    df = pd.DataFrame({
        "firm": ["Acme"] * 5 + ["Zed"] * 50, "overall_rating": [4] * 55,
        "headline": [f"h{i}" for i in range(55)], "pros": ["good"] * 55, "cons": ["bad"] * 55,
    })
    out = load.sample_reviews(df, 10, {"acme"}, {})
    assert out["matched"].sum() == 5 and len(out) == 10
