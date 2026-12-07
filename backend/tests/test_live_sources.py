"""Live search: Grants.gov, the funder list and the Texas web search are read for each search, never from the store."""
import time
from datetime import date, timedelta
from types import SimpleNamespace as NS

from app.sources import grants_gov as gg
from app.sources import live

TODAY = date.today()
PAGE = "Research grants for universities in photochemistry and water quality. " * 10
FOUNDATION = {"type": "foundation", "funder": "Example Foundation", "program": "Research Grants", "url": "https://example.org/grants"}
GRANT = {"source_system": "Grants.gov", "source_record_id": "1", "number": "N-1", "title": "Federal photochemistry",
         "sponsor": "Agency", "agency_code": "AG", "status": "posted", "open_date": None,
         "close_date": TODAY + timedelta(days=20), "cfda": [], "url": "https://www.grants.gov/search-results-detail/1"}


def fakes(texas=(), fail=()):
    calls = {"grant_details": []}

    def list_grants(statuses, timeout=30, cache_ttl_minutes=15):
        return [dict(GRANT)]

    def grant_details(ids, timeout=30, concurrency=8):
        calls["grant_details"] += ids
        return [{"source_record_id": i, "number": "N-1", "title": "Federal photochemistry", "sponsor": "Agency",
                 "description": PAGE, "eligibility_text": "", "close_date": GRANT["close_date"], "url": GRANT["url"]} for i in ids], []

    def search(adapter, profile):
        return list(texas), f"{len(texas)} pages found"

    def fetch(url, timeout=30):
        if url in fail:
            raise gg.SourceError(f"{url}: HTTP 403")
        return PAGE
    return dict(funders=[FOUNDATION], search=search, fetch=fetch, list_grants=list_grants, grant_details=grant_details), calls


def test_one_search_reads_all_three_sources_and_labels_where_each_came_from():
    kw, calls = fakes(texas=[{"url": "https://www.twdb.texas.gov/research/", "title": "Water research"}])
    lister, detailer, info = live.sources({"lanes": ["water"]}, adapter=None, **kw)
    listed = lister(("posted",))
    assert {r["source_system"] for r in listed} == {"Grants.gov", "Funder list"}  # Texas pages join in the detailer
    short = gg.shortlist(listed, horizon_months=3, limit=None)            # the undated funder page stays in
    assert len(short) == 2 and detailer.is_local()
    details, failures = detailer([r["source_record_id"] for r in short])
    assert not failures and calls["grant_details"] == ["1"]
    by = {d.get("found_by"): d for d in details}
    assert by["funder list"]["funder_type"] == "foundation" and by["web search"]["funder_type"] == "state"
    assert by["web search"]["sponsor"] == "Texas state agency (www.twdb.texas.gov)" and by["web search"]["close_date"] is None
    assert info["texas_search"] == "1 pages found" and info["mode"] == "live"
    assert isinstance(info["texas_s"], float)                                  # each run says how long the Texas search took


def test_the_texas_search_runs_while_grants_gov_is_read():
    kw, _ = fakes()
    slow = kw["grant_details"]

    def search(adapter, profile):
        time.sleep(0.6); return [{"url": "https://gov.texas.gov/grants", "title": "Grants"}], "1 pages found"

    def grant_details(ids, **k):
        time.sleep(0.6); return slow(ids, **k)
    kw.update(search=search, grant_details=grant_details)
    lister, detailer, _ = live.sources({"lanes": ["x"]}, adapter=None, **kw)
    t = time.time()
    details, _ = detailer([r["source_record_id"] for r in lister(("posted",))])
    assert time.time() - t < 1.0 and len(details) == 3                      # one wait, not two in a row


def test_a_page_that_cannot_be_read_is_a_recorded_failure():
    kw, _ = fakes(texas=[{"url": "https://www.cprit.texas.gov/rfas", "title": "CPRIT"}], fail=("https://www.cprit.texas.gov/rfas",))
    lister, detailer, _ = live.sources({"lanes": ["cancer"]}, adapter=None, **kw)
    details, failures = detailer([r["source_record_id"] for r in lister(("posted",))])
    assert failures == [{"source_record_id": "https://www.cprit.texas.gov/rfas", "error": "https://www.cprit.texas.gov/rfas: HTTP 403"}]
    assert len(details) == 2


def test_a_texas_search_that_breaks_never_stops_the_rest():
    kw, _ = fakes()
    def search(adapter, profile):
        raise ValueError("bad")
    kw["search"] = search
    lister, detailer, info = live.sources({"lanes": ["x"]}, adapter=None, **kw)
    details, _ = detailer([r["source_record_id"] for r in lister(("posted",))])
    assert len(details) == 2 and info["texas_search"] == "failed: ValueError"


def test_the_texas_search_is_skipped_without_the_claude_model():
    assert live.texas_search(NS(name="mock"), {"lanes": ["x"]}) == ([], "skipped: the Texas search needs the Claude model")


def test_the_texas_search_keeps_only_texas_government_addresses_and_counts_its_tokens():
    results = [NS(url="https://gov.texas.gov/grants", title="Governor grants"), NS(url="https://evil.example.com/texas.gov", title="x"),
               NS(url="https://www.txdot.gov/research.html", title="TxDOT research"), NS(url="https://gov.texas.gov/grants", title="dup")]
    reply = NS(usage=NS(input_tokens=900, output_tokens=40),
               content=[NS(type="web_search_tool_result", content=results), NS(type="web_search_tool_result", content=NS(error_code="max_uses_exceeded")),
                        NS(type="text", text="done")])
    sent = {}
    recorded = []
    client = NS(messages=NS(create=lambda **k: sent.update(k) or reply))
    adapter = NS(client=client, model="claude-opus-5-5", _record=recorded.append)
    hits, note = live.texas_search(adapter, {"lanes": ["transportation safety"]})
    assert [h["url"] for h in hits] == ["https://gov.texas.gov/grants", "https://www.txdot.gov/research.html"] and note == "2 pages found"
    assert sent["tools"][0]["allowed_domains"] == live.TEXAS_DOMAINS and "transportation safety" in sent["messages"][0]["content"]
    assert sent["tools"][0]["type"] == "web_search_20260209"                  # filtering search: the basic one cost more tokens
    assert recorded == [{"input_tokens": 900, "output_tokens": 40}]          # its tokens count toward the search's cost


def test_a_failed_texas_search_does_not_stop_the_search():
    def boom(**k):
        raise TimeoutError("slow")
    adapter = NS(client=NS(messages=NS(create=boom)), model="m", _record=lambda u: None)
    assert live.texas_search(adapter, {"lanes": ["x"]}) == ([], "failed: TimeoutError")


def test_info_carries_the_grants_gov_list_time_key():
    kw, _ = fakes()
    lister, _, info = live.sources({"lanes": ["water"]}, adapter=None, **kw)
    lister(("posted",))
    assert "grants_gov_listed_at" in info                    # None here: the injected lister is not the real Grants.gov one
