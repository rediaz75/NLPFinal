// Job Posting Skills Finder: static front end. Reads only site/data/*.json
// (contract: knowledge/data-engineer/json-contract.md). All dataset and pasted
// text is rendered with textContent, never innerHTML.
import { asyncRun, onStatus, warmUp } from "./workerApi.mjs";

const LIB = {
  nltk: { label: "NLTK", cls: "badge-nltk" },
  spacy: { label: "spaCy", cls: "badge-spacy" },
  "spacy+nltk": { label: "spaCy + NLTK", cls: "badge-spacy-nltk" },
};
const COLORS = { nltk: "#1f5fa8", spacy: "#0b7a5f", "spacy+nltk": "#6a3fa0", pos: "#1b7f3b", neu: "#6b6b6b", neg: "#b3261e" };
const cache = new Map();
const rendered = new Set();
const charts = [];

// ---------------------------------------------------------------- helpers
function el(tag, attrs = {}, text) {
  const node = document.createElement(tag);
  for (const [k, v] of Object.entries(attrs)) {
    if (v === undefined || v === null || v === false) continue;
    if (k === "class") node.className = v;
    else node.setAttribute(k, v === true ? "" : String(v));
  }
  if (text !== undefined) node.textContent = String(text);
  return node;
}

function getJSON(name) {
  if (!cache.has(name)) {
    cache.set(
      name,
      fetch(`data/${name}.json`).then((r) => {
        if (!r.ok) throw new Error(`data/${name}.json: HTTP ${r.status}`);
        return r.json();
      }),
    );
  }
  return cache.get(name);
}

const pct = (x) => `${(x * 100).toFixed(1)}%`;
const fmt = (x) => (typeof x === "number" ? x.toLocaleString("en-US") : String(x));
const sentimentWord = (c) => (c >= 0.05 ? "positive" : c <= -0.05 ? "negative" : "neutral");

function showError(message) {
  const box = document.getElementById("load-error");
  box.textContent = message;
  box.hidden = false;
}

function setBadge(panel, library) {
  const info = LIB[library] || { label: library, cls: "" };
  panel.querySelectorAll("[data-badge]").forEach((b) => {
    b.textContent = info.label;
    b.className = `badge ${info.cls}`;
  });
  panel.dataset.library = library;
}

function setNote(panel, text) {
  const note = panel.querySelector("[data-note]");
  if (note) note.textContent = text;
}

function panelsFor(file) {
  return [...document.querySelectorAll(`[data-file="${file}"]`)];
}

// A bar chart with role="img", an aria-label that states the main finding,
// and a "Show data" table twin (knowledge/frontend-viz/accessibility.md).
function barChart(container, { labels, values, aria, datasetLabel, color, format = fmt, columns, rows, max }) {
  container.replaceChildren();
  const height = Math.max(160, labels.length * 24 + 40);
  const box = el("div", { class: "chart-box", style: `height:${height}px` });
  const canvas = el("canvas", { role: "img", "aria-label": aria });
  canvas.append(el("p", {}, aria));
  box.append(canvas);
  container.append(box);
  const details = el("details", { class: "show-data" });
  details.append(el("summary", {}, "Show data"));
  const table = el("table", { class: "data" });
  const thead = el("thead");
  const hr = el("tr");
  (columns || ["Item", datasetLabel]).forEach((c) => hr.append(el("th", { scope: "col" }, c)));
  thead.append(hr);
  const tbody = el("tbody");
  (rows || labels.map((l, i) => [l, format(values[i])])).forEach((r) => {
    const tr = el("tr");
    r.forEach((cell) => tr.append(el("td", {}, cell)));
    tbody.append(tr);
  });
  table.append(thead, tbody);
  details.append(table);
  container.append(details);
  if (!window.Chart) return; // CDN blocked: the table still has the data
  const colors = Array.isArray(color) ? color : labels.map(() => color);
  charts.push(
    new window.Chart(canvas, {
      type: "bar",
      data: { labels, datasets: [{ label: datasetLabel, data: values, backgroundColor: colors, borderWidth: 0 }] },
      options: {
        indexAxis: "y",
        maintainAspectRatio: false,
        animation: window.matchMedia("(prefers-reduced-motion: reduce)").matches ? false : undefined,
        plugins: {
          legend: { display: false },
          tooltip: { callbacks: { label: (ctx) => `${datasetLabel}: ${format(ctx.parsed.x)}` } },
        },
        scales: {
          x: { beginAtZero: true, max, ticks: { precision: values.every(Number.isInteger) ? 0 : undefined, callback: (v) => format(v) } },
          y: { ticks: { autoSkip: false } },
        },
      },
    }),
  );
}

function chartSlot(name) {
  return document.querySelector(`[data-chart="${name}"]`);
}

function chips(list, items) {
  list.replaceChildren(...items.map(({ text, title }) => el("li", { class: "chip", title }, text)));
}

function filterTable(input, tbody, rows, render) {
  const draw = () => {
    const q = input.value.trim().toLowerCase();
    const shown = rows.filter((r) => !q || r.search.includes(q)).slice(0, 200);
    tbody.replaceChildren(...shown.map(render));
    if (!shown.length) {
      const tr = el("tr");
      tr.append(el("td", { colspan: tbody.parentElement.querySelectorAll("th").length }, "No matches."));
      tbody.append(tr);
    }
  };
  input.addEventListener("input", draw);
  draw();
}

function row(cells) {
  const tr = el("tr");
  cells.forEach((c) => tr.append(c instanceof Node ? c : el("td", {}, c)));
  return tr;
}

// ---------------------------------------------------------------- views
const VIEWS = {
  async overview() {
    const [meta, skills, colloc, locations, sentiment] = await Promise.all(
      ["meta", "skills_nltk", "collocations", "locations", "sentiment"].map(getJSON),
    );
    const stats = document.getElementById("overview-stats");
    const s = meta.samples || {};
    const cards = [
      ["Job postings analyzed", fmt(s.nltk_postings)],
      ["Postings parsed by spaCy", fmt(s.spacy_postings)],
      ["Glassdoor reviews scored", fmt(s.reviews)],
      ["Skills in our list", fmt(meta.skill_vocab_size)],
    ];
    stats.replaceChildren(
      ...cards.map(([label, value]) => {
        const card = el("div", { class: "stat" });
        card.append(el("span", { class: "stat-value" }, value), el("span", { class: "stat-label" }, label));
        return card;
      }),
    );
    const top = skills.skills.slice(0, 3).map((x) => `${x.skill} (${pct(x.share)})`).join(", ");
    const phrase = colloc.bigrams[0];
    const loc = locations.locations.find((l) => !l.location.includes("unspecified")) || locations.locations[0];
    const findings = [
      `Most requested skills (NLTK, share of postings): ${top}.`,
      phrase ? `Strongest two-word phrase by log-likelihood ratio: "${phrase.phrase}" (${fmt(phrase.freq)} times).` : null,
      loc ? `Most common location: ${loc.location} (${fmt(loc.postings)} postings).` : null,
      `Glassdoor reviews: mean VADER compound ${sentiment.overall.mean_compound} (${pct(sentiment.overall.pos_share)} positive, n = ${fmt(sentiment.overall.n)}).`,
    ];
    try {
      const ev = await getJSON("eval");
      if (ev.vader) findings.push(`VADER vs. star rating: Pearson r = ${ev.vader.pearson}, Spearman ρ = ${ev.vader.spearman}.`);
      if (ev.skills && ev.skills.extractors) {
        const sp = ev.skills.extractors.spacy_skill_ruler;
        findings.push(`Skill matching on ${ev.skills.n_postings} labeled postings: precision ${sp.precision}, recall ${sp.recall} (agent-labeled, needs human spot-check).`);
      }
    } catch {
      /* eval.json is optional */
    }
    const list = document.getElementById("overview-findings");
    list.replaceChildren(...findings.filter(Boolean).map((f) => el("li", {}, f)));
  },

  async skills() {
    const [nltk, spacy] = await Promise.all([getJSON("skills_nltk"), getJSON("skills")]);
    const max = Math.max(nltk.skills[0]?.share || 0, spacy.skills[0]?.share || 0);
    for (const [data, slot, file] of [[nltk, "skills-nltk", "skills_nltk"], [spacy, "skills-spacy", "skills"]]) {
      panelsFor(file).forEach((p) => {
        setBadge(p, data.library);
        setNote(p, `${data.method}. Share of ${fmt(data.n_postings)} postings.`);
      });
      const top = data.skills.slice(0, 20);
      barChart(chartSlot(slot), {
        labels: top.map((x) => x.skill),
        values: top.map((x) => x.share),
        datasetLabel: "Share of postings",
        color: COLORS[data.library],
        format: pct,
        max,
        aria: `${LIB[data.library].label} top skills: ${top.slice(0, 3).map((x) => `${x.skill} ${pct(x.share)}`).join(", ")}.`,
        columns: ["Skill", "Postings", "Share"],
        rows: top.map((x) => [x.skill, fmt(x.postings), pct(x.share)]),
      });
    }
  },

  async context() {
    const data = await getJSON("skills_in_context");
    panelsFor("skills_in_context").forEach((p) => {
      setBadge(p, data.library);
      setNote(p, `spaCy dependency parse of ${fmt(data.n_postings)} postings: the noun after "experience with", "proficient in", "knowledge of" and similar, plus every item joined to it by "and" or commas. Required or preferred comes from words in the same sentence.`);
    });
    const top = data.skills.slice(0, 15);
    barChart(chartSlot("context"), {
      labels: top.map((x) => x.skill),
      values: top.map((x) => x.count),
      datasetLabel: "Mentions",
      color: COLORS.spacy,
      aria: `Skills named after "experience with" and similar: ${top.slice(0, 3).map((x) => `${x.skill} (${x.count})`).join(", ")}.`,
    });
    const rows = data.skills.map((x) => ({ ...x, search: x.skill.toLowerCase() }));
    filterTable(document.getElementById("context-filter"), document.querySelector("#context-table tbody"), rows, (x) =>
      row([x.skill, fmt(x.count), fmt(x.required), fmt(x.preferred), x.in_vocab ? "yes" : "no", x.example]),
    );
  },

  async words() {
    const [words, colloc, chunks] = await Promise.all([getJSON("top_words"), getJSON("collocations"), getJSON("noun_chunks")]);
    panelsFor("top_words").forEach((p) => {
      setBadge(p, words.library);
      setNote(p, `RegexpTokenizer + English and job-posting stopwords + FreqDist over ${fmt(words.n_postings)} postings.`);
    });
    const tw = words.all.slice(0, 20);
    barChart(chartSlot("words"), {
      labels: tw.map((x) => x.term),
      values: tw.map((x) => x.count),
      datasetLabel: "Count",
      color: COLORS.nltk,
      aria: `Top words: ${tw.slice(0, 3).map((x) => x.term).join(", ")}.`,
      columns: ["Word", "Count", "Share of postings"],
      rows: tw.map((x) => [x.term, fmt(x.count), pct(x.doc_freq)]),
    });
    panelsFor("collocations").forEach((p) => {
      setBadge(p, colloc.library);
      setNote(p, `Bigram and trigram collocation finders over ${fmt(colloc.n_postings)} postings, phrases seen at least ${colloc.min_freq} times, never across two postings.`);
    });
    const n = document.getElementById("phrase-n");
    const m = document.getElementById("phrase-measure");
    const drawPhrases = () => {
      const key = m.value === "pmi" ? `${n.value}_by_pmi` : n.value;
      const list = (colloc[key] || []).slice(0, 20);
      const byFreq = m.value !== "pmi" && (colloc.ranking || {})[n.value] === "freq";
      const measure = m.value === "pmi" ? "pmi" : byFreq ? "freq" : "llr";
      barChart(chartSlot("phrases"), {
        labels: list.map((x) => x.phrase),
        values: list.map((x) => x[measure]),
        datasetLabel: { pmi: "PMI", llr: "Log-likelihood ratio", freq: "Frequency" }[measure],
        color: COLORS.nltk,
        format: (v) => (typeof v === "number" ? v.toFixed(1) : v),
        aria: `Top ${n.value === "bigrams" ? "two" : "three"}-word phrases by ${measure === "freq" ? "frequency" : measure.toUpperCase()}: ${list.slice(0, 3).map((x) => x.phrase).join(", ")}.`,
        columns: ["Phrase", "Frequency", "LLR", "PMI"],
        rows: list.map((x) => [x.phrase, fmt(x.freq), x.llr.toFixed(1), x.pmi.toFixed(2)]),
      });
    };
    n.addEventListener("change", drawPhrases);
    m.addEventListener("change", drawPhrases);
    drawPhrases();
    panelsFor("noun_chunks").forEach((p) => {
      setBadge(p, chunks.library);
      setNote(p, `spaCy noun chunks, lemmatized (so "databases" counts as "database"), counted with NLTK FreqDist over ${fmt(chunks.n_postings)} postings.`);
    });
    const tc = chunks.chunks.slice(0, 20);
    barChart(chartSlot("chunks"), {
      labels: tc.map((x) => x.phrase),
      values: tc.map((x) => x.count),
      datasetLabel: "Count",
      color: COLORS["spacy+nltk"],
      aria: `Top noun phrases: ${tc.slice(0, 3).map((x) => x.phrase).join(", ")}.`,
      columns: ["Noun phrase", "Count", "Postings"],
      rows: tc.map((x) => [x.phrase, fmt(x.count), fmt(x.postings)]),
    });
  },

  async companies() {
    const [companies, sentiment] = await Promise.all([getJSON("companies"), getJSON("sentiment")]);
    panelsFor("sentiment").forEach((p) => {
      setBadge(p, sentiment.library);
      setNote(p, `VADER compound score (−1 to 1) on Glassdoor review text, for companies with at least ${sentiment.min_reviews} matched reviews (${sentiment.join.companies_with_min_reviews} of ${fmt(sentiment.join.posting_companies)} posting companies).`);
    });
    const bc = sentiment.by_company.slice(0, 30);
    if (bc.length) {
      barChart(chartSlot("sentiment-company"), {
        labels: bc.map((x) => x.company),
        values: bc.map((x) => x.mean_compound),
        datasetLabel: "Mean compound",
        color: bc.map((x) => COLORS[sentimentWord(x.mean_compound).slice(0, 3)]),
        format: (v) => (typeof v === "number" ? v.toFixed(2) : v),
        aria: `Employer sentiment: highest ${bc[0].company} (${bc[0].mean_compound}), lowest ${bc[bc.length - 1].company} (${bc[bc.length - 1].mean_compound}).`,
        columns: ["Company", "Mean compound", "Sentiment", "Positive share", "Reviews"],
        rows: bc.map((x) => [x.company, x.mean_compound.toFixed(3), sentimentWord(x.mean_compound), pct(x.pos_share), fmt(x.n)]),
      });
    } else {
      chartSlot("sentiment-company").replaceChildren(el("p", { class: "note" }, "No company had enough matched reviews in this sample."));
    }
    const br = sentiment.by_rating;
    barChart(chartSlot("sentiment-rating"), {
      labels: br.map((x) => `${x.rating} star${x.rating > 1 ? "s" : ""}`),
      values: br.map((x) => x.mean_compound),
      datasetLabel: "Mean compound",
      color: br.map((x) => COLORS[sentimentWord(x.mean_compound).slice(0, 3)]),
      format: (v) => (typeof v === "number" ? v.toFixed(2) : v),
      aria: `Mean VADER compound rises with star rating: ${br.map((x) => `${x.rating} star ${x.mean_compound}`).join(", ")}.`,
      columns: ["Rating", "Mean compound", "Sentiment", "Reviews"],
      rows: br.map((x) => [String(x.rating), x.mean_compound.toFixed(3), sentimentWord(x.mean_compound), fmt(x.n)]),
    });
    panelsFor("companies").forEach((p) => {
      setBadge(p, companies.library);
      setNote(p, `From the company_name column of ${fmt(companies.n_postings)} postings. Top skills come from NLTK skill matching. Sentiment is shown only with at least 30 matched reviews.`);
    });
    const rows = companies.companies.map((c) => ({ ...c, search: c.company.toLowerCase() }));
    filterTable(document.getElementById("company-filter"), document.querySelector("#company-table tbody"), rows, (c) => {
      const s = c.review_sentiment;
      const sent = s ? `${sentimentWord(s.mean_compound)} (${s.mean_compound.toFixed(2)}, ${fmt(s.n)} reviews)` : "not enough reviews";
      return row([c.company, fmt(c.postings), c.top_skills.join(", "), sent]);
    });
  },

  async locations() {
    await groupView("locations", "location", "locations", "Where the postings are");
  },

  async titles() {
    await groupView("titles", "title", "titles", "Most common job titles");
  },

  async entities() {
    const [samples, ents] = await Promise.all([getJSON("samples"), getJSON("entities")]);
    panelsFor("samples").forEach((p) => setBadge(p, samples.library));
    const select = document.getElementById("sample-select");
    select.replaceChildren(...samples.samples.map((s, i) => el("option", { value: i }, `${s.title} · ${s.company}`)));
    const draw = () => renderSample(document.getElementById("sample-text"), samples.samples[Number(select.value)]);
    select.addEventListener("change", draw);
    if (samples.samples.length) draw();
    panelsFor("entities").forEach((p) => {
      setBadge(p, ents.library);
      setNote(p, `spaCy NER over ${fmt(ents.n_postings)} descriptions. ORG entities that are really skills are removed; people are never shown. An ORG matched the posting's own company in ${pct(ents.org_matches_company_rate)} of postings.`);
    });
    const names = { ORG: "Organizations", GPE: "Cities, states, countries", LOC: "Other locations" };
    for (const label of ["ORG", "GPE", "LOC"]) {
      const top = (ents[label] || []).slice(0, 12);
      const slot = chartSlot(`ent-${label}`);
      slot.replaceChildren();
      slot.append(el("h4", {}, `${names[label]} (${label})`));
      const inner = el("div");
      slot.append(inner);
      barChart(inner, {
        labels: top.map((x) => x.text),
        values: top.map((x) => x.count),
        datasetLabel: "Mentions",
        color: COLORS.spacy,
        aria: `Most mentioned ${label}: ${top.slice(0, 3).map((x) => x.text).join(", ") || "none"}.`,
      });
    }
  },

  async find() {
    /* the form is wired once at start-up */
  },
};

async function groupView(file, field, slot, title) {
  const data = await getJSON(file);
  const items = data[file];
  panelsFor(file).forEach((p) => {
    setBadge(p, data.library);
    setNote(p, `From the ${field} column of ${fmt(data.n_postings)} postings (normalized). Groups with fewer than ${data.min_postings} postings (${fmt(data.other_postings)} postings in total) are left out. Top skills come from NLTK skill matching.`);
  });
  const top = items.slice(0, 15);
  barChart(chartSlot(slot), {
    labels: top.map((x) => x[field]),
    values: top.map((x) => x.postings),
    datasetLabel: "Postings",
    color: COLORS.nltk,
    aria: `${title}: ${top.slice(0, 3).map((x) => `${x[field]} (${x.postings})`).join(", ")}.`,
  });
  const rows = items.map((x) => ({ ...x, search: x[field].toLowerCase() }));
  const input = document.getElementById(`${field}-filter`);
  filterTable(input, document.querySelector(`#${field}-table tbody`), rows, (x) => row([x[field], fmt(x.postings), x.top_skills.join(", ")]));
}

// Entity highlighting from displaCy manual-format JSON (character offsets).
function renderSample(container, sample) {
  container.replaceChildren();
  if (!sample) return;
  const ents = [...sample.ents].sort((a, b) => a.start - b.start);
  let pos = 0;
  for (const e of ents) {
    if (e.start < pos) continue;
    container.append(document.createTextNode(sample.text.slice(pos, e.start)));
    const mark = el("mark", { class: `ent ent-${e.label}`, "data-label": e.label }, sample.text.slice(e.start, e.end));
    mark.append(el("span", { class: "ent-label" }, e.label));
    container.append(mark);
    pos = e.end;
  }
  container.append(document.createTextNode(sample.text.slice(pos)));
}

// ---------------------------------------------------------------- Find Skills
const EXAMPLE = `Data Analyst

We are looking for a data analyst to join our reporting team.

Responsibilities:
• Build dashboards in Power BI and Tableau for business stakeholders.
• Write SQL queries against our data warehouse and automate reports with Python.
• Present findings to leadership.

Requirements:
• 2+ years of experience with SQL, Python and Microsoft Excel.
• Strong communication and problem solving skills.
• Experience with project management is a plus.`;

function wireFind() {
  const form = document.getElementById("find-form");
  const text = document.getElementById("posting");
  const count = document.getElementById("posting-count");
  const button = document.getElementById("find-button");
  const statusBox = document.getElementById("find-status");
  const results = document.getElementById("find-results");
  const updateCount = () => {
    count.textContent = `${text.value.length.toLocaleString("en-US")} / 20,000 characters`;
  };
  text.addEventListener("input", updateCount);
  text.addEventListener("focus", () => warmUp(), { once: true });
  onStatus((msg) => {
    if (button.disabled) statusBox.textContent = msg === "Ready" ? "Finding skills…" : msg;
  });
  document.getElementById("example-button").addEventListener("click", () => {
    text.value = EXAMPLE;
    updateCount();
    text.focus();
  });
  document.getElementById("clear-button").addEventListener("click", () => {
    text.value = "";
    updateCount();
    results.hidden = true;
    statusBox.textContent = "";
    text.focus();
  });
  form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const value = text.value.trim();
    statusBox.className = "status";
    if (!value) {
      statusBox.textContent = "Paste a job description first.";
      return;
    }
    const looksLikeLink = /^https?:\/\//i.test(value) || /^www\./i.test(value) || (!/\s/.test(value) && /\.[a-z]{2,}\//i.test(value));
    if (looksLikeLink) {
      statusBox.textContent = "Links can't be read. Open the posting, copy the description text and paste it here.";
      return;
    }
    button.disabled = true;
    button.setAttribute("aria-busy", "true");
    statusBox.textContent = "Starting Python…";
    const started = performance.now();
    const { result, error } = await asyncRun(value);
    button.disabled = false;
    button.removeAttribute("aria-busy");
    if (error) {
      statusBox.className = "status error";
      statusBox.textContent = `Something went wrong: ${error}. Select Find skills to try again.`;
      return;
    }
    statusBox.textContent = `Done in ${((performance.now() - started) / 1000).toFixed(1)} s. Analyzed with NLTK ${result.nltk_version} in your browser.`;
    await renderFind(result);
  });
}

async function renderFind(result) {
  const results = document.getElementById("find-results");
  results.hidden = false;
  chips(
    document.getElementById("skill-chips"),
    result.skills.map((s) => ({ text: s.count > 1 ? `${s.skill} ×${s.count}` : s.skill, title: `${s.skill}: ${s.count} mention(s)` })),
  );
  document.getElementById("find-empty").hidden = result.skills.length > 0;
  document.getElementById("find-count").textContent =
    `${result.skills.length} skill(s) found · ${fmt(result.word_count)} words (${fmt(result.unique_words)} different).`;
  const words = result.top_words.slice(0, 10);
  barChart(document.getElementById("find-words"), {
    labels: words.map((w) => w.term),
    values: words.map((w) => w.count),
    datasetLabel: "Count",
    color: COLORS.nltk,
    aria: words.length ? `Top words in your posting: ${words.slice(0, 3).map((w) => w.term).join(", ")}.` : "No words found.",
  });
  const phrases = [...result.bigrams.slice(0, 6), ...result.trigrams.slice(0, 4)].filter((p) => p.count > 1 || result.word_count < 400);
  const list = document.getElementById("find-phrases");
  list.replaceChildren(...phrases.map((p) => el("li", {}, `${p.phrase} (${p.count})`)));
  if (!phrases.length) list.append(el("li", {}, "No repeated phrases."));
  try {
    const top = await getJSON("skills_nltk");
    const found = new Set(result.skills.map((s) => s.skill.toLowerCase()));
    const missing = top.skills.filter((s) => !found.has(s.skill.toLowerCase())).slice(0, 12);
    chips(document.getElementById("find-missing"), missing.map((s) => ({ text: s.skill, title: `In ${pct(s.share)} of dataset postings` })));
  } catch {
    /* optional */
  }
}

// ---------------------------------------------------------------- tabs
function wireTabs() {
  const tabs = [...document.querySelectorAll('[role="tab"]')];
  const select = (tab, focus = false) => {
    tabs.forEach((t) => {
      const on = t === tab;
      t.setAttribute("aria-selected", String(on));
      t.tabIndex = on ? 0 : -1;
      document.getElementById(t.getAttribute("aria-controls")).hidden = !on;
    });
    if (focus) tab.focus();
    const name = tab.id.replace("tab-", "");
    if (location.hash !== `#${name}`) history.replaceState(null, "", `#${name}`);
    if (!rendered.has(name)) {
      rendered.add(name);
      VIEWS[name]().catch((err) => {
        rendered.delete(name);
        showError(`Could not load this view: ${err.message}`);
      });
    }
  };
  tabs.forEach((tab, i) => {
    tab.addEventListener("click", () => select(tab));
    tab.addEventListener("keydown", (e) => {
      const keys = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: tabs.length - 1 };
      if (e.key in keys) {
        e.preventDefault();
        select(tabs[(keys[e.key] + tabs.length) % tabs.length], true);
      }
    });
  });
  const fromHash = tabs.find((t) => `#${t.id.replace("tab-", "")}` === location.hash);
  select(fromHash || tabs[0]);
}

async function footer() {
  try {
    const meta = await getJSON("meta");
    const v = meta.versions || {};
    document.getElementById("footer-build").textContent =
      `Data built ${meta.built_at} with NLTK ${v.nltk} and spaCy ${v.spacy} (${v.model}); derived data license: ${meta.derived_data_license}.`;
  } catch (err) {
    showError(`Could not load the data files: ${err.message}`);
  }
}

window.addEventListener("DOMContentLoaded", () => {
  wireTabs();
  wireFind();
  footer();
});
