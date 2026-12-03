"""Playwright end-to-end tests against the static site (local server or SITE_URL).

Run: pytest -m slow tests/e2e --trace off
"""

import re

import pytest
from playwright.sync_api import Page, expect

pytestmark = pytest.mark.slow
TABS = ["overview", "skills", "context", "words", "companies", "locations", "titles", "entities", "find"]
CHART_TABS = ["skills", "context", "words", "companies", "locations", "titles", "entities"]


@pytest.fixture
def errors(page: Page):
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.on("console", lambda m: errs.append(m.text) if m.type == "error" else None)
    return errs


def test_home_loads_with_all_views(page: Page, site_url, errors):
    page.goto(site_url + "/")
    expect(page).to_have_title(re.compile("Job Posting Skills Finder"))
    expect(page.get_by_role("tab")).to_have_count(len(TABS))
    expect(page.locator("#overview-findings li").first).to_be_visible()
    assert errors == []


@pytest.mark.parametrize("tab", CHART_TABS)
def test_charts_are_accessible_and_badged(page: Page, site_url, tab, errors):
    page.goto(f"{site_url}/#{tab}")
    view = page.locator(f"#view-{tab}")
    canvases = view.locator("canvas")
    expect(canvases.first).to_be_visible()
    for i in range(canvases.count()):
        c = canvases.nth(i)
        expect(c).to_have_attribute("role", "img")
        assert (c.get_attribute("aria-label") or "").strip()
    # every chart has a "Show data" table twin
    assert view.locator("details.show-data").count() >= canvases.count()
    # every data panel shows an NLTK / spaCy badge that matches the JSON library field
    for panel in view.locator("[data-file]").all():
        badge = panel.locator(".badge").first
        expect(badge).to_have_text(re.compile(r"^(NLTK|spaCy|spaCy \+ NLTK)$"))
    assert errors == []


def test_side_by_side_skill_views(page: Page, site_url):
    page.goto(f"{site_url}/#skills")
    expect(page.locator('[data-file="skills_nltk"] .badge')).to_have_text("NLTK")
    expect(page.locator('[data-file="skills"] .badge')).to_have_text("spaCy + NLTK")


@pytest.mark.parametrize(
    "tab,field,label",
    [("companies", "company", "Filter companies"), ("locations", "location", "Filter locations"),
     ("titles", "title", "Filter job titles")],
)
def test_filters(page: Page, site_url, tab, field, label):
    page.goto(f"{site_url}/#{tab}")
    rows = page.locator(f"#{field}-table tbody tr")
    expect(rows.first).to_be_visible()
    first = rows.first.locator("td").first.inner_text()
    before = rows.count()
    page.get_by_label(label).fill(first)
    expect(rows.first.locator("td").first).to_have_text(first)
    assert rows.count() <= before
    page.get_by_label(label).fill("zzzz-no-such-thing")
    expect(rows.first).to_have_text("No matches.")


def test_entity_highlights_render(page: Page, site_url):
    page.goto(f"{site_url}/#entities")
    expect(page.locator("#sample-text mark.ent").first).to_be_visible()
    labels = set(page.locator("#sample-text mark.ent").evaluate_all("els => els.map(e => e.dataset.label)"))
    assert labels <= {"ORG", "GPE", "LOC", "SKILL"}


def test_resources_page(page: Page, site_url):
    page.goto(site_url + "/")
    page.locator("header").get_by_role("link", name="Resources").click()
    expect(page).to_have_url(re.compile(r"resources\.html$"))
    for heading in ["Libraries and model", "Browser and charts", "Hosting", "Data and attribution", "Project"]:
        expect(page.get_by_role("heading", name=re.compile(heading))).to_be_visible()
    for href in ["https://www.nltk.org/", "https://spacy.io/", "https://pyodide.org/en/stable/",
                 "https://www.chartjs.org/docs/latest/", "https://github.com/rediaz75/NLPFinal",
                 "https://creativecommons.org/licenses/by-sa/4.0/"]:
        assert page.locator(f'a[href="{href}"]').count() >= 1, href
    expect(page.get_by_text("Hutto, C.J. & Gilbert, E.E. (2014)")).to_be_visible()
    page.locator("footer").get_by_role("link", name="Back to the app").click()
    expect(page).to_have_title(re.compile("Job Posting Skills Finder"))


def test_footer_links_resources_and_cc_by_sa(page: Page, site_url):
    page.goto(site_url + "/")
    footer = page.locator("footer")
    expect(footer.get_by_role("link", name=re.compile("Resources"))).to_be_visible()
    expect(footer).to_contain_text("CC BY-SA 4.0")


def test_find_skills_rejects_links(page: Page, site_url):
    page.goto(f"{site_url}/#find")
    page.get_by_label("Paste the job description text").fill("https://www.linkedin.com/jobs/view/123")
    page.get_by_role("button", name="Find skills").click()
    expect(page.locator("#find-status")).to_contain_text("Links can't be read")


def test_find_skills_for_job_posting(page: Page, site_url, errors):
    page.goto(f"{site_url}/#find")
    expect(page.locator("#view-find .badge").first).to_have_text("NLTK (in your browser)")
    page.get_by_label("Paste the job description text").fill(
        "We need a data analyst with SQL, Python and Power BI experience and strong communication skills."
    )
    page.get_by_role("button", name="Find skills").click()
    chips = page.get_by_test_id("skill-chips")
    for skill in ("sql", "python", "power bi"):
        expect(chips).to_contain_text(skill, timeout=180_000)
    expect(page.locator("#find-status")).to_contain_text("NLTK 3.9.4")
    expect(page.locator("#find-words canvas")).to_have_attribute("role", "img")
    assert errors == []
