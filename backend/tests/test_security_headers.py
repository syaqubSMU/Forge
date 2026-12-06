"""Browser protections set by the application: enforced headers, report-only CSP, no-store on private endpoints,
and the salt_missing flag. No gate, cap, budget or access-code logic is involved."""
import pytest
from fastapi.testclient import TestClient
from app.main import create_app, CSP_REPORT_ONLY

ADMIN = {"X-Admin-Token": "admin-secret-token-for-tests-1234567890"}
ENFORCED = {"x-content-type-options": "nosniff", "referrer-policy": "no-referrer", "x-frame-options": "DENY",
            "permissions-policy": "camera=(), microphone=(), geolocation=(), payment=()"}


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", ADMIN["X-Admin-Token"]); monkeypatch.setenv("FORGE_SALT", "test-salt-value")
    return TestClient(create_app(":memory:", lister=lambda *a, **k: [], detailer=lambda *a, **k: None))


def test_headers_on_pages_api_errors_and_oversize(client):
    for r in (client.get("/"), client.get("/config.js"), client.get("/api/admin/environment", headers=ADMIN),
              client.get("/api/admin/environment"),                       # 401
              client.get("/no-such-page"),                                 # 404
              client.post("/api/runs", content=b"x" * 500_000, headers={"content-type": "application/json"})):  # 413 from middleware
        for k, v in ENFORCED.items():
            assert r.headers.get(k) == v, (r.url, k)
        assert r.headers["content-security-policy-report-only"] == CSP_REPORT_ONLY


def test_csp_is_report_only_and_has_no_reporting_endpoint(client):
    r = client.get("/")
    assert "content-security-policy" not in r.headers                      # not enforced
    assert "report-uri" not in CSP_REPORT_ONLY and "report-to" not in CSP_REPORT_ONLY
    for part in ("default-src 'self'", "frame-ancestors 'none'", "object-src 'none'"):
        assert part in CSP_REPORT_ONLY
    assert "unsafe-inline" not in CSP_REPORT_ONLY


def test_no_store_on_private_endpoints_only(client):
    for path in ("/api/admin/environment", "/api/admin/runs", "/api/access/check", "/api/runs/abc"):
        assert client.get(path, headers=ADMIN).headers.get("cache-control") == "no-store", path
    assert client.post("/api/runs", json={}).headers.get("cache-control") == "no-store"
    assert "no-store" not in (client.get("/about.html").headers.get("cache-control") or "")


def test_pages_styles_and_scripts_are_checked_for_a_newer_copy_on_every_visit(client):
    """Without this a browser can keep an old app.css or app.js under new HTML after a redesign deploy."""
    for path in ("/", "/about.html", "/app.css", "/app.js"):
        assert client.get(path).headers.get("cache-control") == "no-cache", path
    assert client.get("/config.js").headers.get("cache-control") == "no-store"   # its route keeps the stricter rule


def test_salt_missing_flag(monkeypatch, client):
    assert client.get("/api/admin/environment", headers=ADMIN).json()["salt_missing"] is False
    monkeypatch.delenv("FORGE_SALT")
    c = TestClient(create_app(":memory:", lister=lambda *a, **k: [], detailer=lambda *a, **k: None))
    j = c.get("/api/admin/environment", headers=ADMIN).json()
    assert j["salt_missing"] is (j["database"] == "postgres")        # only hosted Postgres without a salt is flagged
    monkeypatch.setenv("FORGE_SALT", "x")
    c = TestClient(create_app(":memory:", lister=lambda *a, **k: [], detailer=lambda *a, **k: None))
    assert c.get("/api/admin/environment", headers=ADMIN).json()["salt_missing"] is False
