"""Owner, 7 Dec 2026: no search limits and no budget stop until the end of 15 Dec Central; both return after it."""
from datetime import datetime, timedelta, timezone
from app import main
from tests.test_access_codes import run
from tests.test_open_window import window  # noqa: F401  (fixture)


def test_pause_on_before_the_date_and_off_after(monkeypatch):
    future = (datetime.now(timezone.utc) + timedelta(days=1)).isoformat()
    past = (datetime.now(timezone.utc) - timedelta(days=1)).isoformat()
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", future); assert main.limits_paused()
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", past); assert not main.limits_paused()
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", ""); assert not main.limits_paused()
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", "garbage"); assert not main.limits_paused()


def test_default_ends_after_15_december_central():
    end = datetime.fromisoformat(main.LIMITS_OFF_UNTIL_DEFAULT)
    assert end == datetime(2026, 12, 16, 6, 0, tzinfo=timezone.utc)


def test_daily_public_and_hourly_caps_skipped_while_paused(window, monkeypatch):
    window.db.set_setting("public_daily_cap", 1); window.db.set_setting("daily_cap", 1); window.db.set_setting("rate_limit_per_hour", 1)
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", (datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
    assert [run(window).status_code for _ in range(3)] == [200, 200, 200]
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", "")                 # after the pause the caps apply again
    assert run(window).status_code in (429, 503)


def test_budget_raised_once_to_11_and_admin_can_lower_it_after(monkeypatch):
    monkeypatch.setenv("FORGE_PILOT_BUDGET_RAISE", "11.0")
    import tempfile, os
    path = os.path.join(tempfile.mkdtemp(), "b.db")
    app = main.create_app(path); d = app.state.db
    assert d.settings()["pilot_budget_usd"] == 11.0
    d.set_setting("pilot_budget_usd", 8.0)
    main.create_app(path)                                   # a restart does not raise it again
    assert d.settings()["pilot_budget_usd"] == 8.0


def test_reserve_and_budget_stop_off_while_paused_and_back_after(window, monkeypatch):
    from tests.test_open_window import make, err
    for i in range(6): make(window, f"tester {i + 1}", 3)
    make(window, "owner", 2)                                  # the whole budget reserved to code holders
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", (datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
    window.db.set_setting("pilot_budget_usd", 1.0)
    window.db.set_setting("price_per_mtok_input", 1000.0); window.db.set_setting("price_per_mtok_output", 1000.0)
    assert run(window).status_code == 200                     # demo window: a public search runs despite the reserve
    assert run(window).status_code == 200                     # spend is past the budget, but the stop is off during the pause
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", "")
    r = run(window)
    assert r.status_code == 503 and "used up" in err(r)["message"]   # after the pause the budget stop applies again
    window.db.set_setting("pilot_budget_usd", window.db.spent_usd() + 1.0)   # spend fits, the reserve does not
    assert "reserved for approved testers" in err(run(window))["message"]    # after the pause the reserve applies again
