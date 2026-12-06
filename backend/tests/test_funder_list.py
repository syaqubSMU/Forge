"""Foundation and state funders from funders.json: stored next to Grants.gov, quoted from the page text, never given a
deadline nobody entered, and kept in the shortlist when undated."""
import json
import os
from datetime import date, timedelta

import pytest

from app import store
from app.db import Database
from app.sources import funder_list as fl
from app.sources import grants_gov as gg

PAGE = "The foundation funds basic research in photochemistry at universities. " * 10
A = {"type": "foundation", "funder": "Example Foundation", "program": "Research Grants", "url": "https://example.org/grants"}
B = {"type": "state", "funder": "Example State Agency", "program": "Water Research", "url": "https://agency.example.gov/research",
     "deadline": (date.today() + timedelta(days=30)).isoformat(), "checked": "2026-12-06"}


def fetch_ok(url, timeout=30):
    return PAGE


def test_funder_pages_are_stored_with_their_text_and_only_entered_deadlines():
    db = Database(":memory:")
    out = store.ingest_funders(db, entries=[A, B], fetcher=fetch_ok)
    assert out["pages_stored"] == 2 and out["pages_failed"] == [] and out["removed"] == 0
    listed = store.stored_lister(db)(("posted",))
    by = {r["sponsor"]: r for r in listed}
    assert by["Example Foundation"]["close_date"] is None                     # no deadline entered: Not stated, never guessed
    assert by["Example State Agency"]["close_date"] == date.fromisoformat(B["deadline"])
    details, failed = store.stored_detailer(db)([r["source_record_id"] for r in listed])
    assert not failed and {d["funder_type"] for d in details} == {"foundation", "state"}
    assert all(d["description"] == PAGE for d in details)                     # the text the validator checks quotes against


def test_undated_funder_pages_stay_in_the_shortlist_but_undated_grants_gov_records_do_not():
    db = Database(":memory:")
    store.ingest_funders(db, entries=[A], fetcher=fetch_ok)
    federal = {"source_system": "Grants.gov", "source_record_id": "1", "close_date": None}
    short = gg.shortlist(store.stored_lister(db)(("posted",)) + [federal], horizon_months=3)
    assert [r["sponsor"] for r in short] == ["Example Foundation"]


def test_a_failed_page_keeps_its_old_text_is_logged_and_a_removed_funder_leaves_the_store():
    db = Database(":memory:")
    store.ingest_funders(db, entries=[A, B], fetcher=fetch_ok)

    def blocked(url, timeout=30):
        raise gg.SourceError(f"{url}: HTTP 403")
    out = store.ingest_funders(db, entries=[A], fetcher=blocked)
    assert out["pages_failed"][0]["url"] == A["url"] and out["removed"] == 1
    rows = db.q("SELECT sponsor, detail FROM opportunities")
    assert [r["sponsor"] for r in rows] == ["Example Foundation"] and json.loads(rows[0]["detail"])["description"] == PAGE
    assert db.q("SELECT COUNT(*) c FROM api_calls WHERE source='Funder list' AND ok=0", one=True)["c"] == 1


def test_a_store_holding_only_the_funder_list_still_pulls_grants_gov_live():
    db = Database(":memory:")
    store.ingest_funders(db, entries=[A], fetcher=fetch_ok)
    live = []
    lister, _ = store.sources(db, live_lister=lambda *a, **k: live.append(1) or [], live_detailer=lambda *a, **k: ([], []))
    lister(("posted",))
    assert live == [1]


def test_page_text_keeps_main_content_and_drops_menus_and_scripts():
    html = "<nav>Menu Home</nav><main><h1>Grants</h1><script>x=1</script><p>Apply by May&nbsp;1.</p><footer>f</footer></main>"
    assert fl.page_text(html) == "Grants Apply by May 1."


def test_the_shipped_funder_list_is_valid(monkeypatch):
    monkeypatch.undo()                                                          # the real loader, not the suite's empty list
    entries = fl.load(os.path.join(os.path.dirname(__file__), "..", "funders.json"))
    assert entries and len({e["url"] for e in entries}) == len(entries)


def test_a_bad_entry_is_refused(tmp_path, monkeypatch):
    monkeypatch.undo()                                                          # the real loader, not the suite's empty list
    p = tmp_path / "f.json"
    p.write_text(json.dumps({"funders": [{"type": "federal", "funder": "X", "url": "https://x.org"}]}))
    with pytest.raises(ValueError):
        fl.load(str(p))
