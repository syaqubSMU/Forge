"""Public usage counters for the technical page (owner, 7 Dec 2026): totals only, no personal data."""
from tests.test_access_codes import run
from tests.test_open_window import window  # noqa: F401  (fixture)


def test_counters_start_at_zero_and_count_searches(window):
    c = window.get("/api/counters")
    assert c.status_code == 200 and c.headers["cache-control"] == "no-store"
    j = c.json(); assert j["searches"] == 0 and j["ai_calls"] == 0
    assert run(window).status_code == 200
    j = window.get("/api/counters").json()
    assert j["searches"] == 1 and j["searches_completed"] == 1 and j["announcements_rated"] >= 1 and j["ai_calls"] == j["announcements_rated"] + j["assistant_answers"]


def test_counters_carry_no_inputs_or_visitors(window):
    run(window)
    body = window.get("/api/counters").text
    assert "visitor" not in body and "input_text" not in body and "run_id" not in body
