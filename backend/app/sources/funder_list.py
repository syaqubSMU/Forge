"""Foundation and state funders from the research office's own list (backend/funders.json).

There is no free feed of foundation or Texas state opportunities, so a person chooses each funder page and SIGNAL
reads that page's text. The model quotes that text and the validator checks every quote against it, exactly as for
Grants.gov. A deadline is only ever the one a person entered from the page; otherwise it stays Not stated.
"""
import hashlib
import json
import os
import re
from datetime import date

import httpx

from .grants_gov import USER_AGENT, SourceError, clean_text

SYSTEM = "Funder list"
DEFAULT_PATH = os.environ.get("FORGE_FUNDERS", os.path.join(os.path.dirname(__file__), "..", "..", "funders.json"))
MAX_CHARS = 30000                      # ponytail: one page per funder; a longer page is cut, never summarised
TYPES = ("foundation", "state")


def load(path=DEFAULT_PATH) -> list:
    with open(path, encoding="utf-8") as f:
        entries = json.load(f)["funders"]
    for e in entries:                  # a bad entry stops the ingest with its url named, rather than storing half a list
        if e.get("type") not in TYPES or not str(e.get("url", "")).startswith("https://") or not e.get("funder"):
            raise ValueError(f"funders.json: each entry needs type ({'/'.join(TYPES)}), funder and an https url: {e}")
        if e.get("deadline"):
            date.fromisoformat(e["deadline"])
    return entries


def record_id(url: str) -> str:
    return "fl-" + hashlib.sha256(url.encode()).hexdigest()[:12]


def page_text(raw_html: str) -> str:
    """The readable text of a page: <main> when the page has one, without scripts, menus, headers or footers."""
    m = re.search(r"(?is)<main\b.*?</main>", raw_html)
    s = m.group(0) if m else raw_html
    s = re.sub(r"(?is)<(script|style|noscript|nav|header|footer|aside|form|svg)\b.*?</\1>", " ", s)
    return clean_text(re.sub(r"\s+", " ", s))[:MAX_CHARS]


def fetch_page(url, timeout=30.0) -> str:
    try:
        r = httpx.get(url, timeout=timeout, follow_redirects=True, headers={"User-Agent": USER_AGENT})
    except httpx.HTTPError as e:
        raise SourceError(f"{url}: {type(e).__name__}")
    if r.status_code != 200:
        raise SourceError(f"{url}: HTTP {r.status_code}")
    if "html" not in r.headers.get("content-type", ""):   # a PDF or file download has no text we can quote reliably
        raise SourceError(f"{url}: not a web page ({r.headers.get('content-type', 'unknown type')})")
    text = page_text(r.text)
    if len(text.split()) < 50:          # an empty shell or a page that needs a browser: nothing to quote
        raise SourceError(f"{url}: page has too little readable text")
    return text


def detail(e: dict, text: str) -> dict:
    """Same shape as a Grants.gov detail record, so the pipeline treats every source alike."""
    return {"source_record_id": record_id(e["url"]), "number": "", "title": e.get("program") or e["funder"],
            "sponsor": e["funder"], "description": text, "eligibility_text": "", "applicant_types": [],
            "close_date": date.fromisoformat(e["deadline"]) if e.get("deadline") else None,
            "posting_date": None, "archive_date": None, "last_updated": None,
            "award_floor": None, "award_ceiling": None, "cost_sharing": None, "related_opportunity_ids": [],
            "funder_type": e["type"], "found_by": "funder list", "deadline_checked": e.get("checked"), "url": e["url"]}
