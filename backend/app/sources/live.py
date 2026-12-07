"""Live sources for one search: nothing is read from a stored copy.

  Grants.gov      the whole current list, then the full text of every record in the deadline window
  Funder list     the foundation pages in funders.json, read now
  Texas search    one Claude web search limited to Texas government sites; the pages it finds are read now

Every page is read by this server, and the model quotes only that text, so the validator checks quotes from all
three sources the same way. A page that cannot be read is a recorded failure, never a silent gap.
"""
import os
import time
from concurrent.futures import ThreadPoolExecutor, TimeoutError as FutureTimeout
from datetime import date
from urllib.parse import urlparse

from . import funder_list as fl
from . import grants_gov as gg

TEXAS = "Texas web search"
TEXAS_DOMAINS = ["texas.gov", "txdot.gov"]          # subdomains included: gov.texas.gov, cprit.texas.gov, highered.texas.gov ...
MAX_TEXAS_PAGES = 8                                  # ponytail: a few pages per search keeps cost and time flat; raise if results are thin
TEXAS_SEARCHES = 3
# Speed (owner request: a live search under 30 s). The Texas search is a model call that takes about a minute, so it
# can no longer set the pace. It starts first and runs while Grants.gov and the funder pages are read; when those
# are done it gets TEXAS_GRACE_S more, and never longer than TEXAS_BUDGET_S from its start. If it has not finished,
# its pages are dropped, the model call is abandoned, and the run says so (info and a recorded source failure).
TEXAS_BUDGET_S = float(os.environ.get("FORGE_TEXAS_BUDGET_S", "15"))
TEXAS_GRACE_S = float(os.environ.get("FORGE_TEXAS_GRACE_S", "2"))
TEXAS_ON = os.environ.get("FORGE_TEXAS_SEARCH", "on").strip().lower() != "off"      # off: the search is not started and not paid for
PAGE_TIMEOUT_S = float(os.environ.get("FORGE_PAGE_TIMEOUT_S", "10"))   # one funder or Texas page; was the 30 s source timeout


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
        # abandoned at the budget with no SDK retry: a retry would start a second paid call whose pages could not be used either
        bounded = client.with_options(timeout=TEXAS_BUDGET_S, max_retries=0) if hasattr(client, "with_options") else client
        r = bounded.messages.create(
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
    timings = info["timings_ms"] = {}               # per stage, so a slow search says where the time went

    def read(e, by, timeout):
        try:
            return {**fl.detail(e, fetch(e["url"], timeout=timeout)), "found_by": by}, None
        except gg.SourceError as x:
            return None, {"source_record_id": e["url"], "error": str(x)[:200]}

    def texas_job(timeout):
        t = time.time()
        hits, info["texas_search"] = search(adapter, profile)
        with ThreadPoolExecutor(max_workers=max(1, len(hits))) as pool:
            done = list(pool.map(lambda h: read(_texas_entry(h), "web search", min(timeout, PAGE_TIMEOUT_S)), hits))
        info["texas_s"] = round(time.time() - t, 1)  # the search and its page reads, so a slow run says where the time went
        return done

    def lister(statuses=("posted",), timeout=30.0, cache_ttl_minutes=15, **_):
        bg = ThreadPoolExecutor(max_workers=1)
        texas["t0"] = time.time()
        if TEXAS_ON:
            texas["job"] = bg.submit(texas_job, timeout)
        else:
            info["texas_search"] = "off: not run (FORGE_TEXAS_SEARCH=off)"
        bg.shutdown(wait=False)
        t = time.time()
        recs = list_grants(statuses, timeout=timeout, cache_ttl_minutes=cache_ttl_minutes)
        timings["list_ms"] = int((time.time() - t) * 1000)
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
        grant_ids = [i for i in ids if i not in pages]
        page_ids = [i for i in ids if i in pages]
        t0 = time.time()

        def funders_job():
            t = time.time()
            with ThreadPoolExecutor(max_workers=max(1, min(len(page_ids), concurrency))) as pool:
                out = list(pool.map(lambda rid: read(pages[rid], "funder list", min(timeout, PAGE_TIMEOUT_S)), page_ids))
            timings["funder_pages_ms"] = int((time.time() - t) * 1000)
            return out

        with ThreadPoolExecutor(max_workers=1) as fpool:        # funder pages and Grants.gov details are read at the same time
            ffut = fpool.submit(funders_job)
            t = time.time()
            details, failures = grant_details(grant_ids, timeout=timeout, concurrency=concurrency)
            timings["grants_details_ms"] = int((time.time() - t) * 1000)
            done = ffut.result()
        job = texas.get("job")
        if job is not None:
            elapsed = time.time() - texas.get("t0", t0)
            wait = max(0.0, min(TEXAS_GRACE_S, TEXAS_BUDGET_S - elapsed)) if not job.done() else 0.0
            t = time.time()
            try:
                done += job.result(timeout=wait)
            except FutureTimeout:                    # not finished in time: its pages are dropped, never silently
                note = f"Texas search did not finish in time (budget {TEXAS_BUDGET_S:g} s); its pages were not read"
                info["texas_search"] = note
                failures.append({"source_record_id": "texas web search", "error": note})
            except Exception as e:                   # a slow or broken Texas search never stops the rest of the search
                info["texas_search"] = f"failed: {type(e).__name__}"
            timings["texas_wait_ms"] = int((time.time() - t) * 1000)
        seen = set()
        for d, f in done:
            if d and d["source_record_id"] not in seen:
                seen.add(d["source_record_id"]); details.append(d)
            elif f:
                failures.append(f)
        return details, failures
    detailer.is_local = lambda: True                 # no cap by nearest deadline: every record in the window is read, then ranked
    return lister, detailer, info
