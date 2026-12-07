"""FORGE_RETRIEVAL=registry: rank everything stored, re-read the best candidates live, group by the deadline window.
Fakes only: no model call and no network."""
from datetime import date, timedelta

import pytest
from fastapi.testclient import TestClient

import app.main as mainmod
from app import store
from app.adapters import registry
from app.adapters.base import ModelAdapter
from app.main import create_app, retrieval_mode
from app.sources import grants_gov as gg
from app.sources import live
from app.sources import registry as reg
from tests.test_access_codes import ADMIN
from tests.test_pipeline import TODAY, factors_json, opp

BODY = {"input_type": "pi_name", "input_text": "x", "profile": {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}}


class SrcMock(ModelAdapter):
    """Quotes the right source for whichever record it is shown, so every answer validates."""
    name = "mock-priced"
    client = None

    def complete(self, system, prompt):
        src = next(l for l in prompt.splitlines() if "source_id: " in l and "researcher-profile" not in l).split("source_id: ")[1].rstrip("]")
        self._record({"input_tokens": 10, "output_tokens": 5})
        return factors_json(src=src)


def stored(i, days, status="posted", title="Photoreceptor mechanisms in plants", **kw):
    return {**opp(i, days=days or 0, title=title, **kw), "status": status, "close_date": None if days is None else TODAY + timedelta(days=days)}


def as_detail(o):
    return {k: v for k, v in o.items() if k not in ("open_date", "source_system", "agency_code", "status", "cfda")}


STORE = [stored(1, 30), stored(2, 400), stored(3, None), stored(4, None, status="forecasted"), stored(5, 20, title="Battery materials", desc="Supports energy storage characterization."),
         {**stored(6, -10), "title": "Photoreceptor expired"}]


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", ADMIN["X-Admin-Token"]); monkeypatch.setenv("FORGE_SALT", "s")
    monkeypatch.setitem(registry.PROVIDERS, "mock", lambda: SrcMock())
    app = create_app(":memory:")
    db = app.state.db
    store.ingest(db, statuses=("posted", "forecasted"), lister=lambda st, **k: [{k2: v for k2, v in o.items() if k2 in
                 ("source_system", "source_record_id", "number", "title", "sponsor", "agency_code", "status", "open_date", "close_date", "url")}
                 for o in STORE if o["status"] in st],
                 detailer=lambda ids, **k: ([as_detail(o) for o in STORE if o["source_record_id"] in ids], []))
    for k, v in {"require_access_code": False, "public_daily_cap": 100, "daily_cap": 100, "rate_limit_per_hour": 100, "max_judgments": 15}.items():
        db.set_setting(k, v)
    c = TestClient(app); c.db = db; c.monkeypatch = monkeypatch
    return c


def fresh_ok(monkeypatch, changed_title="Photoreceptor mechanisms (fresh)", fail=()):
    def fetch_one(rid, timeout):
        if rid in fail:
            raise gg.SourceError(f"fetchOpportunity: HTTP 503")
        o = next(x for x in STORE if x["source_record_id"] == rid)
        return {**o, "title": changed_title, "description": o["description"] + " Read fresh.", "doc_type": "forecast" if o["status"] == "forecasted" else "synopsis"}
    monkeypatch.setattr(reg, "fetch_one", fetch_one)


def test_the_default_is_live_and_nothing_changes(client, monkeypatch):
    monkeypatch.delenv("FORGE_RETRIEVAL", raising=False)
    assert retrieval_mode() == "live"
    assert client.get("/api/admin/environment", headers=ADMIN).json()["retrieval_mode"] == "live"
    monkeypatch.setenv("FORGE_RETRIEVAL", "nonsense")
    assert retrieval_mode() == "live"                                  # anything but 'registry' counts as live
    seen = []
    monkeypatch.setattr(mainmod.live_sources, "sources", lambda profile, adapter: (seen.append(1) or
                        (lambda *a, **k: [dict(o) for o in STORE if o["status"] == "posted"],
                         lambda ids, **k: ([dict(o) for o in STORE if o["source_record_id"] in ids], []), {"mode": "live"})))
    r = client.post("/api/runs", json=BODY)
    assert r.status_code == 200 and seen and r.json()["counters"]["retrieval_mode"] == "live"
    assert client.db.q("SELECT retrieval_mode FROM runs", one=True)["retrieval_mode"] == "live"
    assert all("window_group" not in x for x in r.json()["results"])    # live results are unchanged: no new fields


def test_registry_ranks_everything_stored_without_a_date_gate_and_groups_by_window(client, monkeypatch):
    monkeypatch.setenv("FORGE_RETRIEVAL", "registry"); fresh_ok(monkeypatch)
    r = client.post("/api/runs", json=BODY)
    assert r.status_code == 200, r.text
    by = {x["url"].rsplit("/", 1)[1]: x for x in r.json()["results"]}
    assert set(by) == {"1", "2", "3", "4", "6"}                         # 5 (battery) shares no term; the others are kept whatever their date
    assert by["1"]["window_group"] == "within_window"                   # 30 days, inside 3 months
    assert by["2"]["window_group"] == "later"                           # 400 days: no longer excluded, only grouped
    assert by["3"]["window_group"] == "rolling_or_not_stated" and by["4"]["window_group"] == "rolling_or_not_stated"
    assert by["6"]["window_group"] == "deadline_passed"
    assert by["4"]["source_status"] == "forecasted"                     # forecasts are ranked and judged too
    assert all(x["text_source"] == "live" for x in by.values())
    c = r.json()["counters"]
    assert c["retrieval_mode"] == "registry" and c["registry"]["ranked_records"] == 6 and c["registry"]["reread_live"] == 5
    assert c["registry"]["stored_copy_retrieved_at"]
    row = client.db.q("SELECT retrieval_mode, stored_copy_at FROM runs", one=True)
    assert row["retrieval_mode"] == "registry" and row["stored_copy_at"] == c["registry"]["stored_copy_retrieved_at"]


def test_the_model_judges_the_fresh_text(client, monkeypatch):
    monkeypatch.setenv("FORGE_RETRIEVAL", "registry"); fresh_ok(monkeypatch, changed_title="Fresh title from the sponsor")
    r = client.post("/api/runs", json=BODY)
    assert {x["title"] for x in r.json()["results"]} == {"Fresh title from the sponsor"}


def test_a_failed_reread_judges_the_stored_text_flags_it_and_records_the_failure(client, monkeypatch):
    monkeypatch.setenv("FORGE_RETRIEVAL", "registry"); fresh_ok(monkeypatch, fail=("1",))
    r = client.post("/api/runs", json=BODY)
    by = {x["url"].rsplit("/", 1)[1]: x for x in r.json()["results"]}
    assert by["1"]["text_source"] == "stored" and by["2"]["text_source"] == "live"
    assert any(f.startswith("Stored copy, retrieved ") and "live re-read failed" in f for f in by["1"]["currency_flags"])
    assert by["1"]["title"] == "Photoreceptor mechanisms in plants"       # the stored text was judged
    fails = r.json()["source_failures"]
    assert any(f["source_id"].endswith("/1") and "live re-read failed" in f["error"] and "judged the stored copy retrieved" in f["error"] for f in fails)
    assert r.json()["counters"]["registry"]["reread_stored"] == 1


def test_registry_with_an_empty_store_falls_back_to_live_and_says_so(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", ADMIN["X-Admin-Token"]); monkeypatch.setenv("FORGE_SALT", "s"); monkeypatch.setenv("FORGE_RETRIEVAL", "registry")
    monkeypatch.setitem(registry.PROVIDERS, "mock", lambda: SrcMock())
    monkeypatch.setattr(mainmod.live_sources, "sources", lambda profile, adapter: (
        lambda *a, **k: [dict(o) for o in STORE if o["status"] == "posted"],
        lambda ids, **k: ([dict(o) for o in STORE if o["source_record_id"] in ids], []), {"mode": "live"}))
    app = create_app(":memory:")
    for k, v in {"require_access_code": False, "rate_limit_per_hour": 100}.items():
        app.state.db.set_setting(k, v)
    r = TestClient(app).post("/api/runs", json=BODY)
    assert r.status_code == 200 and r.json()["counters"]["retrieval_mode"] == "live"
    assert "stored copy is empty" in r.json()["source"]["registry_unavailable"]


def test_window_group_and_no_gate_shortlist():
    t = date(2026, 12, 7)
    assert reg.window_group(None, 3, t) == "rolling_or_not_stated"
    assert reg.window_group(t + timedelta(days=91), 3, t) == "within_window" and reg.window_group(t + timedelta(days=92), 3, t) == "later"
    assert reg.window_group(t - timedelta(days=1), 3, t) == "deadline_passed"
    recs = [{"source_record_id": str(i), "close_date": d, "source_system": "Grants.gov"} for i, d in enumerate([t + timedelta(days=5), t + timedelta(days=900), None, t - timedelta(days=3)])]
    assert len(gg.shortlist(recs, 3, today=t, limit=None)) == 1
    assert len(gg.shortlist(recs, 3, today=t, limit=None, no_gate=True)) == 4


def test_a_forecast_record_is_read_from_the_forecast_object_with_no_invented_deadline():
    d = {"opportunityNumber": "HHS-1", "opportunityTitle": "Forecast title", "docType": "forecast", "synopsis": None,
         "forecast": {"forecastDesc": "<p>Funds are expected for imaging research.</p>", "estApplicationResponseDate": "Jun 23, 2025 12:00:00 AM EDT",
                      "estSynopsisPostingDate": "Apr 14, 2025 12:00:00 AM EDT", "fiscalYear": 2025, "postingDate": "Aug 07, 2024 12:00:00 AM EDT",
                      "applicantTypes": [{"id": "06", "description": "Public and State controlled institutions of higher education"}],
                      "awardCeiling": "1500000", "costSharing": False}}
    n = gg._normalize_detail(d, "42")
    assert "Funds are expected for imaging research." in n["description"] and "Forecast only, not open for applications" in n["description"]
    assert "estimated application due date 2025-06-23" in n["description"]
    assert n["close_date"] is None and n["posting_date"] == date(2024, 8, 7)             # an estimate is never shown as a deadline
    assert n["eligibility_text"].startswith("Applicant types listed by the sponsor: Public and State controlled")
    assert "Forecast only: not yet open for applications" in n["currency_flags"] and n["doc_type"] == "forecast" and n["award_ceiling"] == 1500000


def test_ingest_reads_again_stored_records_that_have_no_text():
    from app.db import Database
    db = Database(":memory:")
    lst = lambda st, **k: [{"source_system": "Grants.gov", "source_record_id": "9", "number": "N", "title": "T", "sponsor": "S", "agency_code": "A",
                            "status": "forecasted", "open_date": None, "close_date": None, "url": "u"}]
    store.ingest(db, statuses=("forecasted",), lister=lst, detailer=lambda ids, **k: ([{**as_detail(opp(9)), "description": ""}], []))
    asked = []
    store.ingest(db, statuses=("forecasted",), lister=lst, detailer=lambda ids, **k: (asked.append(list(ids)) or [{**as_detail(opp(9)), "description": "now with text"}], []))
    assert asked == [["9"]]                                                                # re-read because it was stored empty
    asked.clear()
    store.ingest(db, statuses=("forecasted",), lister=lst, detailer=lambda ids, **k: (asked.append(list(ids)) or [], []))
    assert asked == [[]]                                                                   # with text now: not re-read


def test_a_record_that_left_the_sponsors_list_is_not_ranked(client, monkeypatch):
    monkeypatch.setenv("FORGE_RETRIEVAL", "registry"); fresh_ok(monkeypatch)
    client.db.q("UPDATE opportunities SET listed_at='2020-01-01T00:00:00+00:00' WHERE source_record_id='2'", write=True)   # not seen by the newest ingest
    r = client.post("/api/runs", json=BODY)
    assert "2" not in {x["url"].rsplit("/", 1)[1] for x in r.json()["results"]}
    assert r.json()["source"]["no_longer_listed_skipped"] == 1


def test_acceptance_script_reports_ranks_and_recall(tmp_path, capsys):
    import json, sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "scripts"))
    import retrieval_acceptance as ra
    from app.db import Database
    path = str(tmp_path / "acc.db")
    db = Database(path)
    store.ingest(db, statuses=("posted", "forecasted"), lister=lambda st, **k: [{k2: v for k2, v in o.items() if k2 in
                 ("source_system", "source_record_id", "number", "title", "sponsor", "agency_code", "status", "open_date", "close_date", "url")}
                 for o in STORE if o["status"] in st],
                 detailer=lambda ids, **k: ([as_detail(o) for o in STORE if o["source_record_id"] in ids], []))
    db.conn.close()
    code = ra.main(["--db", path, "--lane", "photochemistry and flavin biology", "--numbers", "OPP-1,OPP-2,OPP-4,OPP-5,OPP-404", "--json", "--k", "3"])
    out = json.loads(capsys.readouterr().out)
    rows = {r["number"]: r for r in out["per_number"]}
    assert code == 0 and out["k"] == 3
    assert isinstance(rows["OPP-1"]["registry"], int) and isinstance(rows["OPP-1"]["live"], int)          # in the 3-month window: ranked by both
    assert isinstance(rows["OPP-2"]["registry"], int) and "outside the live window" in rows["OPP-2"]["live"]   # 400 days out: registry only
    assert isinstance(rows["OPP-4"]["registry"], int) and "outside the live window" in rows["OPP-4"]["live"]   # forecast: registry only
    assert "no term overlap" in rows["OPP-5"]["registry"]                                                   # battery: never ranked
    assert rows["OPP-404"]["registry"] == "not in the stored copy"
    assert out["recall_at_3"]["registry"] > out["recall_at_3"]["live"] and out["stored_records_ranked"]["registry"] > out["stored_records_ranked"]["live"]
