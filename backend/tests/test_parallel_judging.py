"""Judgments run in parallel; order, logging and failure handling must not depend on timing. Fakes only."""
import threading
import time

from app.adapters.base import ModelAdapter
from app.pipeline import run_match
from app.db import Database, DEFAULT_SETTINGS
from tests.test_pipeline import opp, factors_json

N = 12


class SlowAdapter(ModelAdapter):
    name = "slow"

    def __init__(self, delay=0.15, fail_on=()):
        super().__init__()
        self.delay, self.fail_on = delay, set(fail_on)
        self.active = self.peak = 0
        self._g = threading.Lock()

    def complete(self, system, prompt):
        with self._g:
            self.active += 1; self.peak = max(self.peak, self.active)
        try:
            time.sleep(self.delay)
            for bad in self.fail_on:
                if f"detail/{bad}]" in prompt:
                    raise RuntimeError("rate limited sk-ant-SECRET")
            src = next(l for l in prompt.splitlines() if "search-results-detail" in l).split("source_id: ")[1].rstrip("]")
            self._record({"input_tokens": 10, "output_tokens": 5})
            return factors_json(src=src)
        finally:
            with self._g:
                self.active -= 1


def go(adapter, workers, n=N):
    db = Database(":memory:")
    corpus = [opp(i, days=10 + i) for i in range(1, n + 1)]
    s = dict(DEFAULT_SETTINGS, judge_concurrency=workers, max_judgments=n)
    rid = db.create_run("v", "pi_name", "x", s, "r", adapter.name)
    t = time.time()
    out = run_match(db, rid, adapter, s, {"career_stage": "established", "lanes": ["photochemistry and flavin biology"]}, "q",
                    lister=lambda *a, **k: [dict(o) for o in corpus],
                    detailer=lambda ids, **k: ([dict(o) for o in corpus if o["source_record_id"] in ids], []))
    return out, time.time() - t, db, rid


def test_parallel_is_faster_and_bounded():
    a1 = SlowAdapter(); _, t1, *_ = go(a1, 1)
    a4 = SlowAdapter(); out, t4, *_ = go(a4, 4)
    assert t1 >= N * 0.15 * 0.9
    assert t4 < t1 / 2.5
    assert 1 < a4.peak <= 4 and a1.peak == 1
    assert len(out["results"]) == N and out["counters"]["judged"] == N
    assert set(out["counters"]["timings_ms"]) == {"sources", "rank_and_prepare", "judging", "save"}


def test_results_and_log_order_do_not_depend_on_concurrency():
    o1 = go(SlowAdapter(0.01), 1)[0]; o8 = go(SlowAdapter(0.01), 8)[0]
    assert [r["url"] for r in o1["results"]] == [r["url"] for r in o8["results"]]


def test_one_failed_call_is_logged_and_does_not_sink_the_run():
    out, _, db, rid = go(SlowAdapter(0.01, fail_on=[3]), 4)
    assert out["counters"]["model_failures"] == 1 and len(out["results"]) == N - 1
    fails = db.q("SELECT * FROM run_source_failures WHERE run_id=?", (rid,))
    assert len(fails) == 1 and "RuntimeError" in dict(fails[0])["error"]
    assert "SECRET" not in str(dict(fails[0]))            # the exception text is never stored


def test_token_totals_are_exact_under_concurrency():
    a = SlowAdapter(0.005); go(a, 8, n=20)
    assert a.total_usage == {"input_tokens": 200, "output_tokens": 100} and len(a.call_log) == 20


def test_total_model_failure_marks_the_run_failed_with_a_clear_message(monkeypatch):
    from fastapi.testclient import TestClient
    from app.adapters import registry
    from app.main import create_app
    from tests.test_pipeline import CORPUS

    class Boom(ModelAdapter):
        name = "boom"
        def complete(self, system, prompt): raise RuntimeError("bad key sk-ant-SECRET")

    monkeypatch.setitem(registry.PROVIDERS, "mock", lambda: Boom())
    app = create_app(":memory:", lister=lambda *a, **k: [dict(o) for o in CORPUS],
                     detailer=lambda ids, **k: ([dict(o) for o in CORPUS if o["source_record_id"] in [str(i) for i in ids]], []))
    r = TestClient(app).post("/api/runs", json={"input_type": "pi_name", "input_text": "x",
                             "profile": {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}})
    assert r.status_code == 502 and "nothing was rated" in r.json()["detail"] and "SECRET" not in r.text
    run = app.state.db.q("SELECT status, error FROM runs", one=True)
    assert run["status"] == "failed" and "all 1 calls failed" in run["error"] and "SECRET" not in run["error"]


def test_judging_budget_records_unfinished_calls_and_returns_in_time():
    a = SlowAdapter(delay=2.0)
    db = Database(":memory:")
    corpus = [opp(i, days=10 + i) for i in range(1, 5)]
    s = dict(DEFAULT_SETTINGS, judge_concurrency=4, max_judgments=4, judge_deadline_s=0.3)
    rid = db.create_run("v", "pi_name", "x", s, "r", "slow")
    t = time.time()
    out = run_match(db, rid, a, s, {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}, "q",
                    lister=lambda *x, **k: [dict(o) for o in corpus],
                    detailer=lambda ids, **k: ([dict(o) for o in corpus if o["source_record_id"] in ids], []))
    assert time.time() - t < 1.5 and out["counters"]["model_call_failures"] == 4
    assert "timed out" in dict(db.q("SELECT error FROM run_source_failures WHERE run_id=?", (rid,))[0])["error"]


def test_global_cap_limits_simultaneous_calls_across_runs(monkeypatch):
    import threading, app.pipeline as pl
    monkeypatch.setattr(pl, "_model_slots", threading.BoundedSemaphore(3))
    a = SlowAdapter(0.05)
    ts = [threading.Thread(target=go, args=(a, 8, 6)) for _ in range(3)]
    [t.start() for t in ts]; [t.join() for t in ts]
    assert a.peak <= 3


def test_unreadable_answers_everywhere_also_fail_the_run(monkeypatch):
    from fastapi.testclient import TestClient
    from app.adapters import registry
    from app.adapters.mock import MockAdapter
    from app.main import create_app
    from tests.test_pipeline import CORPUS
    monkeypatch.setitem(registry.PROVIDERS, "mock", lambda: MockAdapter(["{not json"]))
    app = create_app(":memory:", lister=lambda *a, **k: [dict(o) for o in CORPUS],
                     detailer=lambda ids, **k: ([dict(o) for o in CORPUS if o["source_record_id"] in [str(i) for i in ids]], []))
    r = TestClient(app).post("/api/runs", json={"input_type": "pi_name", "input_text": "x",
                             "profile": {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}})
    assert r.status_code == 502 and "could not be read" in r.json()["detail"]
    assert "unreadable" in app.state.db.q("SELECT error FROM runs", one=True)["error"]


def test_calls_queued_behind_the_cap_do_not_start_after_the_deadline(monkeypatch):
    import threading, app.pipeline as pl
    monkeypatch.setattr(pl, "_model_slots", threading.BoundedSemaphore(2))
    a = SlowAdapter(delay=1.0)
    db = Database(":memory:")
    corpus = [opp(i, days=10 + i) for i in range(1, 9)]
    s = dict(DEFAULT_SETTINGS, judge_concurrency=8, max_judgments=8, judge_deadline_s=0.3)
    rid = db.create_run("v", "pi_name", "x", s, "r", "slow")
    run_match(db, rid, a, s, {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}, "q",
              lister=lambda *x, **k: [dict(o) for o in corpus],
              detailer=lambda ids, **k: ([dict(o) for o in corpus if o["source_record_id"] in ids], []))
    started = len(a.call_log)
    time.sleep(2.5)                                  # slots free up; queued calls must not start a paid call
    assert a.peak <= 2 and len(a.call_log) <= 2 and started <= 2


def test_tokens_of_calls_finishing_after_the_deadline_are_not_counted():
    a = SlowAdapter(delay=0.6)
    db = Database(":memory:")
    corpus = [opp(i, days=10 + i) for i in range(1, 5)]
    s = dict(DEFAULT_SETTINGS, judge_concurrency=4, max_judgments=4, judge_deadline_s=0.2)
    rid = db.create_run("v", "pi_name", "x", s, "r", "slow")
    out = run_match(db, rid, a, s, {"career_stage": "e", "lanes": ["photochemistry and flavin biology"]}, "q",
                    lister=lambda *x, **k: [dict(o) for o in corpus],
                    detailer=lambda ids, **k: ([dict(o) for o in corpus if o["source_record_id"] in ids], []))
    time.sleep(1.0)                                   # the four slow calls finish after the run returned
    assert a.total_usage["output_tokens"] == 20 and out["counters"]["output_tokens"] == 0


def test_run_writes_are_batched_and_a_run_reports_each_stage_time():
    """A run's inserts go out together (one commit per table), in order, and counters carry per-stage timings."""
    from app.db import Database
    db = Database(":memory:")
    commits = []
    real = db.conn
    class Spy:
        def __getattr__(self, n): return getattr(real, n)
        def commit(self): commits.append(1); return real.commit()
    db.conn = Spy() if not db.pg else db.conn
    w = db.buffer()
    rid = db.create_run("v", "pi_name", "x", db.settings(), "r", "mock")
    commits.clear()
    for i in range(20):
        w.add_citation(rid, "s", f"q{i}", True, "factor:a")
    w.add_source(rid, "s", "u", "h"); w.add_match(rid, {"a": 1}); w.add_source_failure(rid, "s", "e")
    w.flush()
    assert db.q("SELECT COUNT(*) c FROM run_citations WHERE run_id=?", (rid,), one=True)["c"] == 20
    assert [r["quote"] for r in db.q("SELECT quote FROM run_citations WHERE run_id=? ORDER BY id", (rid,))] == [f"q{i}" for i in range(20)]
    if not db.pg:
        assert len(commits) <= 4                                              # not 23


def test_an_error_while_saving_does_not_drop_the_rows_already_built(monkeypatch):
    """The buffered rows are written in a finally: an ordinary exception on the Nth answer keeps failures, citations and matches of the first N-1."""
    import pytest
    import app.pipeline as pl
    real, calls = pl.validate_factors, []

    def flaky(*a, **k):
        calls.append(1)
        if len(calls) == 5:
            raise RuntimeError("boom")
        return real(*a, **k)
    monkeypatch.setattr(pl, "validate_factors", flaky)
    db = Database(":memory:")
    corpus = [opp(i, days=10 + i) for i in range(1, 9)]
    s = dict(DEFAULT_SETTINGS, judge_concurrency=4, max_judgments=8)
    rid = db.create_run("v", "pi_name", "x", s, "r", "slow")
    ad = SlowAdapter(delay=0.01, fail_on=(1,))                              # item 1 fails in the model: a recorded failure row
    with pytest.raises(RuntimeError):
        run_match(db, rid, ad, s, {"career_stage": "established", "lanes": ["photochemistry and flavin biology"]}, "q",
                  lister=lambda *a, **k: [dict(o) for o in corpus],
                  detailer=lambda ids, **k: ([dict(o) for o in corpus if o["source_record_id"] in ids], []))
    n = lambda t: db.q(f"SELECT COUNT(*) c FROM {t} WHERE run_id=?", (rid,), one=True)["c"]
    assert n("run_source_failures") == 1                                   # the failed model call was kept
    assert n("run_matches") == 4                                           # the four answers saved before the 5th validation raised were kept
    assert n("run_citations") >= 3
