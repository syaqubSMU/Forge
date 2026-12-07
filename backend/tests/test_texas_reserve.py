"""With the Texas search ON, each live run carries a reserve on top of its measured cost, so the budget stop is not late.
Fakes only: no model call, no network."""
import pytest
from fastapi.testclient import TestClient

import app.main as mainmod
from app.adapters import registry
from app.main import create_app, estimated_run_cost, texas_reserve_estimate, texas_reserve_for_run
from app.sources import live
from tests.test_access_codes import ADMIN
from tests.test_pipeline import CORPUS, factors_json, PricedMock
from tests.test_access_codes import detailer


class ClientMock(PricedMock):
    client = object()                                    # a model with a client is one that can start the Texas search


@pytest.fixture
def st():
    return {"max_judgments": 15, "estimated_cost_per_judgment_usd": 0.03, "active_model": "claude", "texas_cost_reserve_usd": 0.30}


def test_the_estimate_gains_the_reserve_only_when_texas_is_on_and_the_model_is_real(st, monkeypatch):
    monkeypatch.setattr(live, "TEXAS_ON", True)
    assert texas_reserve_estimate(st) == 0.30 and estimated_run_cost(st) == 0.75
    assert estimated_run_cost({**st, "active_model": "mock"}) == 0.45               # the mock never pays: unchanged
    assert estimated_run_cost({**st, "texas_cost_reserve_usd": 0.5}) == 0.95        # tunable (setting)
    monkeypatch.setattr(live, "TEXAS_ON", False)
    assert texas_reserve_estimate(st) == 0.0 and estimated_run_cost(st) == 0.45     # search off: no reserve


def test_the_recorded_reserve_needs_a_started_search(st, monkeypatch):
    monkeypatch.setattr(live, "TEXAS_ON", True)
    assert texas_reserve_for_run(st, ClientMock([]), {"texas_search": "0 pages found"}) == 0.30
    assert texas_reserve_for_run(st, ClientMock([]), {"texas_search": "Texas search did not finish in time (budget 15 s)"}) == 0.30   # abandoned: still reserved
    assert texas_reserve_for_run(st, ClientMock([]), {"texas_search": None}) == 0.30   # still running when the run ended
    assert texas_reserve_for_run(st, ClientMock([]), {"texas_search": "off: not run (FORGE_TEXAS_SEARCH=off)"}) == 0.0
    assert texas_reserve_for_run(st, PricedMock([]), {"texas_search": "skipped: the Texas search needs the Claude model"}) == 0.0   # no client
    monkeypatch.setattr(live, "TEXAS_ON", False)
    assert texas_reserve_for_run(st, ClientMock([]), {}) == 0.0


def make_client(monkeypatch, texas_on=True):
    monkeypatch.setenv("ADMIN_TOKEN", ADMIN["X-Admin-Token"]); monkeypatch.setenv("FORGE_SALT", "test-salt-value")
    monkeypatch.setattr(live, "TEXAS_ON", texas_on)
    monkeypatch.setitem(registry.PROVIDERS, "claude", lambda: ClientMock([factors_json()]))
    app = create_app(":memory:")                          # no injected lister: the live path runs, with its sources faked below
    info = {"mode": "live", "texas_search": "0 pages found"}
    monkeypatch.setattr(mainmod.live_sources, "sources",
                        lambda profile, adapter: (lambda *a, **k: [dict(o) for o in CORPUS], detailer, info))
    app.state.db.set_setting("active_model", "claude"); app.state.db.set_setting("require_access_code", False)
    app.state.db.set_setting("max_judgments", 15)
    c = TestClient(app); c.db = app.state.db
    return c


BODY = {"input_type": "pi_name", "input_text": "x", "profile": {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}}


def test_a_live_run_records_the_reserve_beside_the_measured_cost_and_the_budget_sees_both(monkeypatch):
    c = make_client(monkeypatch)
    r = c.post("/api/runs", json=BODY)
    assert r.status_code == 200
    counters = r.json()["counters"]
    assert counters["cost_reserve_usd"] == 0.30 and counters["cost_usd"] is not None and counters["cost_usd"] < 0.30   # measured stays measured
    row = c.db.q("SELECT cost_usd, cost_reserve_usd FROM runs", one=True)
    assert row["cost_reserve_usd"] == 0.30
    assert abs(c.db.spent_usd() - (row["cost_usd"] + 0.30)) < 1e-9                    # the stop counts measured + reserve
    b = c.get("/api/admin/environment", headers=ADMIN).json()
    assert b["budget_stop"]["recorded_spend_estimate_usd"] >= 0.30 and b["budget_stop"]["texas_reserve_per_run_usd"] == 0.30
    assert b["access_codes"]["budget_reservation"]["estimated_run_cost_usd"] == 0.75


def test_with_the_search_off_a_live_run_has_no_reserve(monkeypatch):
    c = make_client(monkeypatch, texas_on=False)
    r = c.post("/api/runs", json=BODY)
    assert r.status_code == 200 and r.json()["counters"]["cost_reserve_usd"] == 0.0
    assert c.db.q("SELECT cost_reserve_usd FROM runs", one=True)["cost_reserve_usd"] is None


def test_the_budget_stop_comes_earlier_because_of_the_reserve(monkeypatch):
    c = make_client(monkeypatch)
    c.db.set_setting("pilot_budget_usd", 1.0)
    assert c.post("/api/runs", json=BODY).status_code == 200                           # measured cost alone would be the estimate 0.75 fits in 1.0
    stop = c.post("/api/runs", json=BODY)
    assert stop.status_code == 503 and stop.json()["detail"]["code"] in ("budget_reached",)
