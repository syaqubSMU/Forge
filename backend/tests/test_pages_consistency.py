"""The static pages make the same claims everywhere: one scope sentence (F3) and one address for the recorded example (F11)."""
import re
from pathlib import Path

PAGES = Path(__file__).resolve().parents[2] / "public" / "signal"
HTML = sorted(PAGES.glob("*.html")) + sorted(PAGES.glob("admin/*.html"))


def _text(fragment: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", "", fragment).split())


def test_scope_sentence_is_identical_on_every_page():
    found = {}
    for p in HTML:
        for m in re.finditer(r"<(\w+)[^>]*\bdata-scope\b[^>]*>(.*?)</\1>", p.read_text(), re.S):
            found.setdefault(_text(m.group(2)), []).append(p.name)
    assert len(found) == 1, found
    assert sum(len(v) for v in found.values()) >= 4      # home, about, how it works, the search


def test_only_live_data_is_shown():
    # no sample or simulated results anywhere. The one exception, decided by the owner on 7 Dec 2026: a single saved real run
    # (recorded-walkthrough.json), shown read-only at ?example=recorded with a label on every page of that view.
    assert not (PAGES / "recorded-run.js").exists() and not (PAGES / "mock-data.js").exists()
    for p in list(HTML) + [PAGES / "app.js"]:
        text = p.read_text()
        for gone in ("data-recorded", "Explore an example", "recorded-run.js", "homecard", "RMODE"):
            assert gone not in text, (p.name, gone)
    # the walkthrough is one static file, linked only from Find funding, and its code path makes no engine call
    for f in ("recorded-walkthrough.json", "recorded-topics.json", "recorded-project.json"):   # one saved real run per search type (owner, 7 Dec)
        assert (PAGES / f).exists(), f
    linkers = [p.name for p in HTML if "example=recorded" in p.read_text()]
    assert linkers == ["match.html"], linkers
    app = (PAGES / "app.js").read_text()
    start = app.index("function loadRecorded()")
    assert "api(" not in app[start:app.index("function lines(id)")]


def test_admin_page_keeps_its_base_path():
    assert '<base href="../">' in (PAGES / "admin" / "index.html").read_text()


# The three shells and one set of names (docs/ia/PHASE1.md, sections D and the glossary)
PUBLIC = {p.name: p.read_text() for p in sorted(PAGES.glob("*.html")) if p.name != "settings.html"}
SHELL = {"index.html": "marketing", "about.html": "marketing", "how-it-works.html": "marketing", "technical.html": "marketing",
         "match.html": "search", "results.html": "workspace", "calendar.html": "workspace", "review.html": "workspace"}
FOOTER = ["Find funding", "How it works", "About", "Privacy and data", "Technical documentation"]
RETIRED = ["Open SIGNAL", "Leave search", "For reviewers", "Review the results", "Edit this search", "Why it matches",
           "Review and confirm simulated alert", "Open the recorded example", "See the recorded example", "Data and privacy"]


def _block(html: str, pattern: str) -> str:
    m = re.search(pattern, html, re.S)
    return m.group(0) if m else ""


def test_every_page_uses_its_shell():
    assert set(PUBLIC) == set(SHELL)
    for name, html in PUBLIC.items():
        assert f'data-shell="{SHELL[name]}"' in html, name


def test_footer_is_the_same_everywhere():
    for name, html in PUBLIC.items():
        nav = _block(html, r'<nav aria-label="Footer">.*?</nav>')
        assert [_text(a) for a in re.findall(r"<a\b[^>]*>(.*?)</a>", nav)] == FOOTER, name


def test_workspace_views_have_one_active_state():
    for name in ("results.html", "calendar.html", "review.html"):
        html = PUBLIC[name]
        header = _block(html, r'<header class="site-header".*?</header>')
        tabs = _block(html, r'<nav class="runnav".*?</nav>')
        assert [_text(a) for a in re.findall(r"<a\b[^>]*>(.*?)</a>", tabs)] == ["Results", "Deadlines", "Funding brief"], name
        assert "aria-current" not in header, name
        assert tabs.count('aria-current="page"') == 1 and f'href="{name}" aria-current="page"' in tabs, name
        assert 'id="edit-search"' in header and 'id="new-search"' in header, name


def test_marketing_and_search_headers():
    for name in ("index.html", "about.html", "how-it-works.html", "technical.html"):
        header = _block(PUBLIC[name], r'<header class="site-header".*?</header>')
        assert '<a class="btn btn-coral site-cta" href="match.html">Find funding</a>' in header, name
        assert '<li data-run-link hidden><a href="results.html">Results</a></li>' in header, name
    header = _block(PUBLIC["match.html"], r'<header class="site-header".*?</header>')
    assert "Exit search" in header                       # owner, 7 Dec: the main menu is on every page, Find funding included
    for name in ("match.html", "results.html", "calendar.html", "review.html"):
        header = _block(PUBLIC[name] if name in PUBLIC else (PAGES / name).read_text(), r'<header class="site-header".*?</header>')
        for href in ("index.html\">Home", "how-it-works.html\">How it works", "about.html\">About"):
            assert href in header, (name, href)


def test_retired_labels_are_gone():
    texts = dict(PUBLIC, **{"app.js": (PAGES / "app.js").read_text()})
    found = [(n, label) for n, t in texts.items() for label in RETIRED if label in t]
    assert not found, found
    for name, html in PUBLIC.items():                   # "Opportunities" never names a destination or a heading
        for tag in re.findall(r"<(?:h[1-3]|a|li)\b[^>]*>(.*?)</(?:h[1-3]|a|li)>", html, re.S):
            assert _text(tag) != "Opportunities", name


# Step 2: the recorded example is an address, never a mode (F1, F22; decision D7)
APP_JS = (PAGES / "app.js").read_text()


def test_example_is_never_remembered_in_the_tab():
    assert "MODE_KEY" not in APP_JS
    assert not re.search(r"setItem\([^)]*signal\.mode", APP_JS)
    for gone in ("recordedChosen", "recordedInputPanel", "sampleRun", "setMode("):
        assert gone not in APP_JS, gone


def test_search_form_starts_empty():
    html = PUBLIC["match.html"]
    assert re.search(r'<input[^>]*id="pi-name"', html) and not re.search(r'<input[^>]*id="pi-name"[^>]*\bvalue=', html)
    for tid in ("lanes", "rules"):
        assert re.search(rf'<textarea[^>]*id="{tid}"[^>]*></textarea>', html), tid


def test_no_simulated_search_anywhere():
    # live data is the product: a copy without an engine says so; it never fakes a search or stands in other results
    for name in ("DEMO", "demoRun", "readDemo", "demo=1"):
        assert name not in APP_JS, name
    assert "Live search is not connected at this address" in APP_JS
    assert "window.SIGNAL = { live: true, api: \"https://forge-signal.onrender.com\" }" in (PAGES / "config.js").read_text()
    assert not (PAGES / "mock-data.js").exists()
    for name, text in list(PUBLIC.items()) + [("app.js", APP_JS)]:
        if name != "technical.html":
            assert not re.search(r"simulat", text, re.I), name


# Step 3: Home carries Step 1 itself (D1, F6)
def test_home_cards_open_step_two_with_the_type_set():
    html = PUBLIC["index.html"]
    assert 'id="startform"' not in html and "<textarea" not in html
    hrefs = re.findall(r'<a class="option" href="([^"]+)"', html)
    assert hrefs == ["match.html?for=pi#details", "match.html?for=project#details", "match.html?for=keywords#details"]
    modes = re.findall(r'name="mode" value="(\w+)"', PUBLIC["match.html"])
    assert [h.split("=")[1].split("#")[0] for h in hrefs] == modes


# Step 4: the four-step search (D2, F22, F25)
def test_every_text_field_says_required_or_optional():
    html = PUBLIC["match.html"]
    details = _block(html, r'<section class="gstep" id="step-details".*?</section>')
    for lab in re.findall(r"<label for=\"[\w-]+\">(.*?)</label>", details, re.S):
        assert "(required)" in lab or "(optional)" in lab, lab


def test_scope_sentence_only_in_step_three():
    html = PUBLIC["match.html"]
    assert html.count("data-scope") == 1
    assert "data-scope" in _block(html, r'<section class="gstep" id="step-criteria".*?</section>')


def test_start_over_and_tab_note_on_review():
    review = _block(PUBLIC["match.html"], r'<section class="gstep" id="step-review".*?</section>')
    assert 'id="start-over"' in review and "This tab only." in review
    assert '"Start over?"' in APP_JS and "confirmFirst(b," in APP_JS


# Step 5: processing and recovery (F9, F14)
def test_every_run_error_offers_a_recovery():
    run = APP_JS[APP_JS.index("function liveRun("):APP_JS.index("tester access code")]
    for call in re.findall(r"showError\((.*?)\);", run):
        line = run[run.index(call):].split("\n", 1)[0]
        # a limit or a missing engine cannot be retried at once: it says so and keeps the entries; it never offers other results
        assert re.search(r'"(retry|edit)"$', call) or "Fix the highlighted" in call or "e.message" in call or "Your entries are still here" in call, call[:60]
    assert '"The search did not finish"' in run and 'Check your connection, then choose Find funding again." : e.message, "retry"' in run


def test_finished_and_empty_states_use_the_agreed_words():
    assert "funding opportunities" in PUBLIC["match.html"] and 'id="donerun"' in PUBLIC["match.html"]
    assert '"No search in this tab"' in APP_JS and "No search in this tab yet" not in APP_JS


# Step 6: results and evidence (F10, F11, F13, E3.4)
def test_results_order_and_exports_note():
    html = PUBLIC["results.html"]
    head = _block(html, r'<div class="page-head run-head".*?id="retrieval".*?</details>')
    assert head.index('id="count"') < head.index('id="caveat"') < head.index('id="retrieval"') < head.index('id="counters"')   # the funnel sits in Data retrieval status (F10a)
    assert 'id="exports-note"' in html


def test_detail_labels_the_four_kinds_of_information():
    detail = APP_JS[APP_JS.index("function renderDetail("):APP_JS.index("/* ---------------------------------------------------------------- pages")]
    order = ["From the announcement", "SIGNAL\\u2019s reading", "Not stated\\u201d means", "Check before applying"]
    assert all(k in detail for k in order)
    shown = [detail.find(k) for k in ("body.appendChild(ev)", "body.appendChild(why)", '"facts-h"', '"elig-h"')]
    assert -1 not in shown and shown == sorted(shown), shown   # quotes, reading, not stated, check: the order the panel shows them
    assert detail.count("Fit is not eligibility") == 2   # one sentence per case, shown once
    assert '"#r=" + encodeURIComponent(rowKey(r))' in APP_JS


# Step 7: Deadlines and Alert draft (F12, F13, F14)
def test_deadline_titles_open_the_result_in_results():
    cal = APP_JS[APP_JS.index("    calendar: function"):APP_JS.index("    review: function")]
    assert '"results.html#r=" + encodeURIComponent(rowKey(r))' in cal


def test_funding_brief_is_copy_and_export_only():
    html = PUBLIC["review.html"]
    assert "<h1>Funding brief</h1>" in html and "<title>Funding brief | FORGE SIGNAL</title>" in html
    for gone in ('id="sendform"', 'id="to"', 'id="confirm"', 'id="send"'):   # no recipient, no confirmation, no send
        assert gone not in html, gone
    assert '/email"' not in APP_JS
    assert 'id="copy-draft">Copy brief text</button>' in html and 'id="dl-brief">Download (.txt)</button>' in html
    share = _block(html, r"<section><h2>Ways to share this list</h2>.*?</section>")
    assert 'id="share"' in share


# Step 8: documentation consistency (B2, F3, F10, F17)
def _h2s(html: str) -> list:
    return [_text(h) for h in re.findall(r"<h2\b[^>]*>(.*?)</h2>", html, re.S)]


def test_documentation_headings():
    assert _h2s(PUBLIC["how-it-works.html"]) == ["Search inputs", "Live funding sources", "Screening methodology", "Relevance evaluation",
                                                 "Evidence verification", "What people decide"]
    assert _h2s(PUBLIC["about.html"]) == ["What it does, and what it does not", "Privacy and data", "Pilot status", "Documentation"]
    assert "<h1>About SIGNAL <span>" in PUBLIC["about.html"]
    for name in ("how-it-works.html", "about.html"):        # the on-page contents list every section, in order
        nav = _block(PUBLIC[name], r'<nav aria-label="On this page">.*?</nav>')
        assert [_text(a) for a in re.findall(r"<a\b[^>]*>(.*?)</a>", nav)] == _h2s(PUBLIC[name]), name


def test_method_lives_in_how_it_works():
    assert 'class="pipeline"' in PUBLIC["how-it-works.html"]
    assert not any('class="pipeline"' in PUBLIC[n] for n in ("about.html", "technical.html"))


def test_technical_names_all_three_sources():
    html = (PAGES / "technical.html").read_text()
    for sec in ("summary-and-data-flow", "live-data-pipeline-how-a-search-works-step-by-step"):
        body = _block(html, rf'<section id="{sec}".*?</section>')
        assert "Grants.gov" in body and "funder list" in body.lower() and "Texas" in body, sec


# Step 9: one token set (DESIGN.md); raw colours live only in :root and print rules
def test_colours_come_from_tokens():
    for name in ("app.css", "technical.css"):
        css = (PAGES / name).read_text()
        css = re.sub(r":root\{.*?\n\}", "", css, count=1, flags=re.S)
        css = re.sub(r"@media print\{.*?\n\}|@media print\{[^\n]*", "", css, flags=re.S)
        raw = re.findall(r"#[0-9A-Fa-f]{3,8}\b|rgba?\(", css)
        assert not raw, (name, raw)
    assert ".eyebrow" not in (PAGES / "app.css").read_text()


# Step 10: phones get one Menu for the workspace actions (D3); it is hidden wherever the links fit
def test_workspace_phone_menu():
    for name in ("results.html", "calendar.html", "review.html"):
        header = _block(PUBLIC[name], r'<header class="site-header".*?</header>')
        assert re.search(r'<button[^>]*id="shell-menu"[^>]*aria-expanded="false"[^>]*aria-controls="shell-actions"', header), name
        assert 'id="shell-actions"' in header, name
    css = (PAGES / "app.css").read_text()
    assert ".site-header .shell-menu{display:none}" in css     # .btn sets display too; this must outrank it
    assert '"Escape"' in APP_JS[APP_JS.index("function wireShellMenu"):APP_JS.index("function wireNewSearch")]


# Phase 3: fixes found by running the four journeys
def test_phase3_journey_fixes():
    assert 's.mode === "live" && !s.system' in APP_JS                    # real live searches carry no source.system
    assert '{ project: "the project description", keywords: "these topics" }' in APP_JS   # the brief names what was searched
    css = (PAGES / "app.css").read_text()
    assert re.search(r"\.site-header \.site-cta\{[^}]*background:var\(--surface\)", css)   # one filled button per page


# Phase 0: a live search says what it read and what it could not
def test_phase0_live_search_provenance():
    assert "source_failures: resp.source_failures || []" in APP_JS            # the server's list of unread pages is kept
    assert "were searched" not in APP_JS                                       # never claims every source was read
    assert "function coverageGaps" in APP_JS and "Coverage may be incomplete" in APP_JS
    assert "grants_gov_listed_at" in APP_JS                                    # the list's own read time, when the server sends it


def test_app_js_parses():
    import shutil, subprocess
    node = shutil.which("node")
    if not node:
        import pytest; pytest.skip("node not installed")
    r = subprocess.run([node, "-e", "new Function(require('fs').readFileSync(process.argv[1],'utf8'))", str(PAGES / "app.js")],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stderr[-400:]


# Phase 1 revision 2 (live data): Data retrieval status, Run ID on every view, Rerun search, Copy draft text
def test_revision2_live_data_workspace():
    res = PUBLIC["results.html"]
    status = _block(res, r'<details class="caveat retrieval" id="retrieval">.*?</details>')
    for part in ('id="sources-read"', 'id="provenance"', 'id="counters"', 'id="failures"', 'id="runid"'):
        assert part in status                                   # one panel says what was read, when, and what was missed
    for page in ("results.html", "calendar.html", "review.html"):
        assert 'href="match.html?rerun=1#review" id="rerun-search">Rerun search</a>' in PUBLIC[page]
    for page in ("calendar.html", "review.html"):
        assert 'id="runid-line"' in PUBLIC[page]                # the same Run ID on Deadlines and Funding brief
    assert 'id="rerun-note"' in PUBLIC["match.html"] and "uses one of today" in PUBLIC["match.html"]
    assert "function retrievalStatus(" in APP_JS and "function failSource(" in APP_JS
    assert 'say("");' in APP_JS[APP_JS.index("function showError("):APP_JS.index("function showDone(")]   # no stale "Search started"
