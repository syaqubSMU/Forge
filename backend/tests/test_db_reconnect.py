"""A hosted database (Neon) drops idle connections; every path must reconnect, and the first error must not be hidden."""
import os
import time

import pytest

from app.db import Database
from app.migrations import MIGRATIONS

PG = os.environ.get("FORGE_TEST_PG_URL")
needs_pg = pytest.mark.skipif(not PG, reason="needs FORGE_TEST_PG_URL")


def fresh():
    import psycopg
    with psycopg.connect(PG, autocommit=True) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public;")
    return Database(PG)


def drop_connection():
    """What Neon does to an idle compute: the server closes our connection."""
    import psycopg
    with psycopg.connect(PG, autocommit=True) as c:
        c.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname=current_database() AND pid<>pg_backend_pid()")
    time.sleep(0.2)


@needs_pg
def test_schema_version_reconnects_after_the_server_drops_the_connection():
    db = fresh(); assert db.schema_version() == MIGRATIONS[-1][0]
    drop_connection()
    assert db.schema_version() == MIGRATIONS[-1][0]            # used to raise "the connection is lost" on every call
    assert db.schema_version() == MIGRATIONS[-1][0]


@needs_pg
def test_normal_queries_and_claims_reconnect_too():
    db = fresh()
    drop_connection(); assert len(db.settings()) > 5
    db.q("INSERT INTO runs(id,created_at,status,input_text) VALUES(?,?,?,?)", ("r1", "now", "ok", "x"), write=True)
    drop_connection(); assert db.q("SELECT COUNT(*) c FROM runs", one=True)["c"] == 1
    drop_connection(); assert db.execute_count("UPDATE runs SET status=? WHERE id=?", ("failed", "r1")) == 1
    drop_connection(); assert db.spent_usd() == 0.0


@needs_pg
def test_the_environment_report_works_after_an_idle_drop(monkeypatch):
    from fastapi.testclient import TestClient
    from app.main import create_app
    monkeypatch.setenv("ADMIN_TOKEN", "t" * 40)
    app = create_app(PG, lister=lambda *a, **k: [], detailer=lambda *a, **k: ([], []))
    c = TestClient(app, raise_server_exceptions=False)
    h = {"X-Admin-Token": "t" * 40}
    assert c.get("/api/admin/environment", headers=h).status_code == 200
    drop_connection()
    r = c.get("/api/admin/environment", headers=h)              # the exact failing call from the first hosted deploy
    assert r.status_code == 200 and r.json()["database"] == "postgres" and r.json()["schema_version"] == MIGRATIONS[-1][0]
    drop_connection()
    assert c.get("/api/health").status_code == 200 and c.get("/api/admin/environment", headers=h).status_code == 200


@needs_pg
def test_a_real_outage_is_reported_not_hidden_as_version_zero():
    db = fresh()
    db.target = "postgresql://postgres@localhost:1/none"       # reconnect can never succeed
    drop_connection()
    import psycopg
    with pytest.raises(psycopg.OperationalError):
        db.schema_version()


def test_reconnect_retries_with_backoff_then_gives_up(monkeypatch):
    db = Database(":memory:"); db.pg = True; calls = []
    def boom(): calls.append(1); raise RuntimeError("down")
    monkeypatch.setattr(db, "_connect", boom); monkeypatch.setattr("app.db.time.sleep", lambda s: None)
    with pytest.raises(RuntimeError): db._reconnect(tries=3)
    assert len(calls) == 3
    state = {"n": 0}
    def flaky():
        state["n"] += 1
        if state["n"] < 3: raise RuntimeError("waking")
    monkeypatch.setattr(db, "_connect", flaky)
    db._reconnect(tries=3); assert state["n"] == 3                  # succeeded on the third try


def test_rollback_failure_does_not_hide_the_first_error():
    class Dead:
        def rollback(self): raise RuntimeError("the connection is lost")
    db = Database(":memory:"); db.conn = Dead()
    db._safe_rollback()                                         # must not raise


def test_schema_version_on_a_fresh_sqlite_database_and_a_missing_table():
    db = Database(":memory:"); assert db.schema_version() == MIGRATIONS[-1][0]
    db.q("DROP TABLE schema_migrations", write=True); assert db.schema_version() == 0
