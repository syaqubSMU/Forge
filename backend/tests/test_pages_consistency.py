"""The static pages make the same claims everywhere: one scope sentence (F3) and one address for the recorded example (F11)."""
import re
from pathlib import Path

PAGES = Path(__file__).resolve().parents[2] / "public" / "signal"
HTML = sorted(PAGES.glob("*.html")) + sorted(PAGES.glob("admin/*.html"))


def _text(fragment: str) -> str:
    return " ".join(re.sub(r"<[^>]+>", "", fragment).split())


def test_scope_sentence_is_identical_on_every_page():
    found = {}
    for p in HTML:
        for m in re.finditer(r"<(\w+)[^>]*\bdata-scope\b[^>]*>(.*?)</\1>", p.read_text(), re.S):
            found.setdefault(_text(m.group(2)), []).append(p.name)
    assert len(found) == 1, found
    assert sum(len(v) for v in found.values()) >= 4      # home, about, how it works, the search


def test_recorded_links_use_their_own_address():
    links = []
    for p in HTML:
        links += [(p.name, m.group(0)) for m in re.finditer(r"<a\b[^>]*\bdata-recorded\b[^>]*>", p.read_text())]
    assert links
    bad = [(n, a) for n, a in links if 'href="results.html?example=recorded"' not in a]
    assert not bad, bad


def test_admin_page_keeps_its_base_path():
    assert '<base href="../">' in (PAGES / "admin" / "index.html").read_text()
