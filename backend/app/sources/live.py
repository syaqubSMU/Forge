"""Live sources for one search: nothing is read from a stored copy.

  Grants.gov      the whole current list, then the full text of every record in the deadline window
  Funder list     the foundation pages in funders.json, read now
  Texas search    one Claude web search limited to Texas government sites; the pages it finds are read now

Every page is read by this server, and the model quotes only that text, so the validator checks quotes from all
three sources the same way. A page that cannot be read is a recorded failure, never a silent gap.
"""
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from urllib.parse import urlparse

from . import funder_list as fl
from . import grants_gov as gg

TEXAS = "Texas web search"
TEXAS_DOMAINS = ["texas.gov", "txdot.gov"]          # subdomains included: gov.texas.gov, cprit.texas.gov, highered.texas.gov ...
MAX_TEXAS_PAGES = 8                                  # ponytail: a few pages per search keeps cost and time flat; raise if results are thin
TEXAS_SEARCHES = 3
TEXAS_WAIT_S = 150                                   # ponytail: past this the Texas pages are dropped and the search goes on


def texas_search(adapter, profile) -> tuple:
    """Return ([{url, title}], note). Uses the search result addresses only, not the model's wording."""
    client = getattr(adapter, "client", None)
    if client is None:
        return [], "skipped: the Texas search needs the Claude model"
    areas = "; ".join(profile.get("lanes") or []) or "university research"
    prompt = ("Search Texas state government websites for grant or funding opportunities, open now or announced for the "
              f"coming year, that could fund university research in: {areas}. Prefer the agencies' own pages for each "
              "program (requests for applications, funding opportunities, grant program pages). Reply with the word done.")
    try:
        r = client.messages.create(
            model=adapter.model, max_tokens=4000, output_config={"effort": "low"},
            # The filtering version: it keeps raw search results out of the context. Measured 2026-12-06 on the live
            # app: the basic web_search_20250305 doubled the search's input tokens (44k -> 101k, +$0.27) for no gain in time.
            tools=[{"type": "web_search_20260209", "name": "web_search", "max_uses": TEXAS_SEARCHES,
                    "allowed_domains": TEXAS_DOMAINS}],
            messages=[{"role": "user", "content": prompt}])
    except Exception as e:                           # never let the extra source break the search; the type only, never a key
        return [], f"failed: {type(e).__name__}"
    u = getattr(r, "usage", None)
    adapter._record({"input_tokens": getattr(u, "input_tokens", 0) or 0, "output_tokens": getattr(u, "output_tokens", 0) or 0})
    hits, seen = [], set()
    for block in r.content:
        if getattr(block, "type", "") != "web_search_tool_result" or not isinstance(block.content, list):
            continue                                 # an error result is an object, not a list
        for res in block.content:
            url = getattr(res, "url", "") or ""
            host = urlparse(url).hostname or ""
            if url.startswith("https://") and url not in seen and any(host == d or host.endswith("." + d) for d in TEXAS_DOMAINS):
                seen.add(url); hits.append({"url": url, "title": getattr(res, "title", "") or host})
    return hits[:MAX_TEXAS_PAGES], f"{len(hits[:MAX_TEXAS_PAGES])} pages found"


def _texas_entry(hit) -> dict:
    host = urlparse(hit["url"]).hostname
    return {"type": "state", "funder": f"Texas state agency ({host})", "program": hit["title"], "url": hit["url"]}


def _list_record(e, system) -> dict:
    return {"source_system": system, "source_record_id": fl.record_id(e["url"]), "number": "", "title": e.get("program") or e["funder"],
            "sponsor": e["funder"], "agency_code": e["type"], "status": "posted", "open_date": None,
            "close_date": date.fromisoformat(e["deadline"]) if e.get("deadline") else None, "cfda": [], "url": e["url"]}


def sources(profile, adapter, funders=None, search=texas_search, fetch=fl.fetch_page, list_grants=None, grant_details=None):
    """(lister, detailer, info) for one search. info is filled as the sources are read and goes back with the run.

    The Texas web search is the slowest part, so it starts first, in the background, and runs while Grants.gov is listed
    and read; its pages join the results at the end of the detailer. They skip the shortlist, which would keep them anyway
    (they are undated), and so are not counted in the listed and in-window figures; info says how many were found."""
    list_grants = list_grants or gg.list_opportunities
    grant_details = grant_details or gg.fetch_details
    info = {"mode": "live", "grants_gov": None, "funder_list": None, "texas_search": None}
    pages = {}                                       # funder-list record id -> entry
    texas = {}

    def read(e, by, timeout):
        try:
            return {**fl.detail(e, fetch(e["url"], timeout=timeout)), "found_by": by}, None
        except gg.SourceError as x:
            return None, {"source_record_id": e["url"], "error": str(x)[:200]}

    def texas_job(timeout):
        t = time.time()
        hits, info["texas_search"] = search(adapter, profile)
        with ThreadPoolExecutor(max_workers=max(1, len(hits))) as pool:
            done = list(pool.map(lambda h: read(_texas_entry(h), "web search", timeout), hits))
        info["texas_s"] = round(time.time() - t, 1)  # the search and its page reads, so a slow run says where the time went
        return done

    def lister(statuses=("posted",), timeout=30.0, cache_ttl_minutes=15, **_):
        bg = ThreadPoolExecutor(max_workers=1)
        texas["job"] = bg.submit(texas_job, timeout)
        bg.shutdown(wait=False)
        recs = list_grants(statuses, timeout=timeout, cache_ttl_minutes=cache_ttl_minutes)
        info["grants_gov"] = f"{len(recs)} listed"
        info["grants_gov_listed_at"] = gg.listed_at(statuses)   # None when the lister is not the real Grants.gov one
        entries = fl.load() if funders is None else funders
        info["funder_list"] = f"{len(entries)} funders listed"
        for e in entries:
            rid = fl.record_id(e["url"])
            if rid not in pages:
                pages[rid] = e
                recs.append(_list_record(e, fl.SYSTEM))
        return recs

    def detailer(record_ids, timeout=30.0, concurrency=8, **_):
        ids = [str(i) for i in record_ids]
        details, failures = grant_details([i for i in ids if i not in pages], timeout=timeout, concurrency=concurrency)
        with ThreadPoolExecutor(max_workers=max(1, concurrency)) as pool:
            done = list(pool.map(lambda rid: read(pages[rid], "funder list", timeout), [i for i in ids if i in pages]))
        job = texas.get("job")
        if job is not None:
            try:
                done += job.result(timeout=TEXAS_WAIT_S)
            except Exception as e:                   # a slow or broken Texas search never stops the rest of the search
                info["texas_search"] = f"failed: {type(e).__name__}"
        seen = set()
        for d, f in done:
            if d and d["source_record_id"] not in seen:
                seen.add(d["source_record_id"]); details.append(d)
            elif f:
                failures.append(f)
        return details, failures
    detailer.is_local = lambda: True                 # no cap by nearest deadline: every record in the window is read, then ranked
    return lister, detailer, info
