"""Ask SIGNAL: answers from the website's own pages, cites them, stores no question text, respects limits and budget."""
import json, pathlib
import pytest
from fastapi.testclient import TestClient

from app import assistant as A
from app.adapters import registry
from app.adapters.base import ModelAdapter
from app.main import create_app

SITE = pathlib.Path(__file__).resolve().parents[2] / "public" / "signal"


class Fake(ModelAdapter):
    name = "claude"
    def __init__(self, text): super().__init__(); self.text, self.max_tokens, self.seen = text, 3000, None
    def complete(self, system, prompt):
        self.seen = (system, prompt); self._record({"input_tokens": 4000, "output_tokens": 200}); return self.text


def test_the_index_is_the_website():
    ix = A.Index(SITE); ix._fresh()
    pages = {d["page"] for d in ix.docs}
    assert {"about.html", "how-it-works.html", "technical.html", "index.html"} <= pages
    assert ix.search("Which sources does it search?") and ix.search("weather forecast tomorrow") == []


def test_privacy_question_finds_the_privacy_section():
    hits = A.Index(SITE).search("What happens to my data? Is it stored?")
    assert any(h["page"] == "about.html" and "Privacy" in h["heading"] for h in hits)


def test_only_cited_excerpts_become_links_and_are_renumbered():
    ix = A.Index(SITE); f = Fake("SIGNAL reads three sources [3]. It quotes them [3][1].")
    out = A.answer(f, ix, "Which sources does SIGNAL read?")
    assert out["model_called"] and len(out["sources"]) == 2
    assert "[1]" in out["answer"] and "[3]" not in out["answer"]
    assert "Answer ONLY from the numbered website excerpts" in f.seen[0] and "<<<\nWhich sources" in f.seen[1]
    assert f.max_tokens == A.MAX_OUTPUT_TOKENS


def test_nothing_found_never_calls_the_model():
    f = Fake("x"); out = A.answer(f, A.Index(SITE), "zzqx plorf")
    assert out["model_called"] is False and f.seen is None and out["sources"][0]["href"] == "about.html"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("FORGE_STATIC", str(SITE))
    fake = Fake("Grants.gov, the funder list and Texas pages [1].")
    monkeypatch.setitem(registry.PROVIDERS, "claude", lambda: fake)
    app = create_app(":memory:"); app.state.db.set_setting("active_model", "claude")
    c = TestClient(app); c.db = app.state.db; c.fake = fake
    return c


def test_ask_answers_logs_cost_and_never_stores_the_question(client):
    r = client.post("/api/ask", json={"question": "Which sources does SIGNAL read? my secret phrase"})
    assert r.status_code == 200 and r.json()["sources"] and r.headers["cache-control"] == "no-store"
    rows = client.db.q("SELECT params FROM api_calls WHERE source='Assistant'")
    assert len(rows) == 1 and json.loads(rows[0]["params"])["cost_usd"] > 0
    dump = json.dumps([dict(x) for x in client.db.q("SELECT * FROM api_calls")]) + json.dumps([dict(x) for x in client.db.q("SELECT * FROM runs")])
    assert "secret phrase" not in dump
    assert client.db.spent_usd() == pytest.approx(client.db.assistant_spent_usd()) and client.db.spent_usd() > 0


def test_ask_refuses_empty_and_too_long(client):
    assert client.post("/api/ask", json={"question": " "}).status_code == 422
    assert client.post("/api/ask", json={"question": "x" * 401}).status_code == 422


def test_ask_hourly_limit(client):
    client.db.set_setting("assistant_per_hour", 2)
    codes = [client.post("/api/ask", json={"question": "How is fit rated?"}).status_code for _ in range(3)]
    assert codes == [200, 200, 429]


def test_ask_stops_at_the_budget(client):
    client.db.set_setting("pilot_budget_usd", 0.0001)
    client.post("/api/ask", json={"question": "How is fit rated?"})          # spends past the tiny budget
    r = client.post("/api/ask", json={"question": "How is fit rated?"})
    assert r.status_code == 503 and "budget" in r.text


def test_ask_has_no_limit_or_budget_stop_while_paused(client, monkeypatch):
    from datetime import datetime, timedelta, timezone
    client.db.set_setting("assistant_per_hour", 1); client.db.set_setting("pilot_budget_usd", 0.0001)
    monkeypatch.setenv("FORGE_LIMITS_OFF_UNTIL", (datetime.now(timezone.utc) + timedelta(days=1)).isoformat())
    assert [client.post("/api/ask", json={"question": "How is fit rated?"}).status_code for _ in range(3)] == [200, 200, 200]


def test_who_built_it_finds_the_pilot_status_section():
    assert any(h["page"] == "about.html" and h["heading"] == "Pilot status" for h in A.Index(SITE).search(A.expand("Who built SIGNAL?")))


def test_two_passages_of_one_section_become_one_link():
    ix = A.Index(SITE)
    hits = ix.search("Which sources does SIGNAL read?")
    hits = [hits[0], dict(hits[0], text="second passage of the same section")] + hits[1:]
    ix.search = lambda q, k=A.TOP_K: hits
    out = A.answer(Fake("One [1]. Two [2]. Both [1] [2]."), ix, "Which sources does SIGNAL read?")
    assert len(out["sources"]) == 1 and "[2]" not in out["answer"] and "[1] [1]" not in out["answer"]
