"""Owner, 7 Dec 2026: no search limits until the end of 15 Dec Central; the budget stop still applies."""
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
