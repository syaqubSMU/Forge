"""Registry retrieval (FORGE_RETRIEVAL=registry): rank EVERYTHING we hold, then read only the best candidates fresh.

  1. Rank every stored Grants.gov record (posted and forecasted) and every stored funder page with the existing BM25.
     No deadline gate: records with a late or missing deadline are ranked like any other.
  2. Take the top candidates (max_judgments, 15) and re-read each official page LIVE, so the model judges fresh text,
     status and deadline.
  3. If a re-read fails, judge the stored text and say so on the result: "Stored copy, retrieved <date>".
  4. The deadline window no longer gates; it groups each result (within_window, later, rolling_or_not_stated).

Nothing here changes the validator, the rubric or Needs verification: the model still quotes only the text it is given.
"""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone

from .. import store
from . import funder_list as fl
from . import grants_gov as gg

STATUSES = ("posted", "forecasted")
REREAD_TIMEOUT_S = 10.0
REREAD_WORKERS = 15


def window_group(close_date, horizon_months, today=None) -> str:
    """Where a result's deadline sits relative to the visitor's window. A grouping field, never a filter."""
    d = gg.days_until(close_date, today)
    if d is None:
        return "rolling_or_not_stated"
    if d < 0:
        return "deadline_passed"
    return "within_window" if d <= int(round(horizon_months * 30.44)) else "later"


def stale_cutoff(newest_listed_at):
    """Grants.gov records are stamped with the time of the ingest that saw them on the sponsor's list. A record not seen by the
    newest ingest (more than two days older) has left the list: archived, closed or withdrawn. It is never deleted, but registry
    retrieval does not rank it, so it cannot be recommended."""
    if not newest_listed_at:
        return ""
    try:
        return (datetime.fromisoformat(newest_listed_at) - timedelta(days=2)).isoformat(timespec="seconds")
    except ValueError:
        return ""


def has_registry(db) -> bool:
    """The registry mode needs a stored Grants.gov copy with text; without one it cannot rank anything."""
    return db.q("SELECT COUNT(*) c FROM opportunities WHERE detail IS NOT NULL AND source_system='Grants.gov'", one=True)["c"] > 0


def fetch_one(rid, timeout):
    return gg.fetch_detail(rid, timeout)


def fetch_funder(entry, timeout):
    return fl.detail(entry, fl.fetch_page(entry["url"], timeout=timeout))


def sources(db, info=None):
    """(lister, detailer, refresher, info). lister and detailer read the stored copy; refresher re-reads the top candidates live."""
    info = info if info is not None else {}
    info.update({"mode": "registry", "system": "Grants.gov + funder list", "stored_copy_retrieved_at": store.as_of(db),
                 "ranked_records": None, "reread_live": 0, "reread_stored": 0})
    sl, sd = store.stored_lister(db), store.stored_detailer(db)

    def lister(statuses=STATUSES, **k):
        recs = sl(STATUSES, **{x: y for x, y in k.items() if x != "statuses"})
        newest = db.q("SELECT MAX(listed_at) m FROM opportunities WHERE source_system='Grants.gov'", one=True)["m"]
        cutoff = stale_cutoff(newest)
        if not cutoff:
            return recs
        current = {r["source_record_id"] for r in db.q("SELECT source_record_id FROM opportunities WHERE source_system='Grants.gov' AND listed_at>=?", (cutoff,))}
        kept = [r for r in recs if r.get("source_system", "Grants.gov") != "Grants.gov" or r["source_record_id"] in current]
        info["no_longer_listed_skipped"] = len(recs) - len(kept)
        return kept

    def detailer(ids, **k):
        details, failures = sd(ids, **k)
        info["ranked_records"] = len(details)
        return details, failures
    detailer.is_local = lambda: True

    def refresher(ranked, timeout=REREAD_TIMEOUT_S):
        """Replace each candidate's stored text with a fresh read where possible. Returns (ranked, failures)."""
        entries = {fl.record_id(e["url"]): e for e in _funder_entries()}
        failures = []

        def one(item):
            d, shared = item
            rid = d["source_record_id"]
            try:
                if rid in entries:
                    fresh = fetch_funder(entries[rid], min(timeout, REREAD_TIMEOUT_S))
                elif rid.startswith("fl-"):
                    raise gg.SourceError("funder page is no longer on the funder list")
                else:
                    fresh = fetch_one(rid, timeout)
            except Exception as e:                    # any failure: judge the stored text, and say so
                when = (d.get("retrieved_at") or "")[:10] or "an earlier date"
                note = f"Stored copy, retrieved {when} (the live re-read failed)"
                d = {**d, "reread": "stored", "currency_flags": list(d.get("currency_flags") or []) + [note]}
                reason = str(e)[:150] if isinstance(e, gg.SourceError) else type(e).__name__
                return (d, shared), {"source_record_id": d["url"], "error": f"live re-read failed ({reason}); judged the stored copy retrieved {when}"}
            keep = {k: d[k] for k in ("sponsor", "found_by", "expansion_matched") if d.get(k)}
            status = d.get("source_status")
            if fresh.get("doc_type") == "synopsis" and status == "forecasted":
                status = "posted"                      # the sponsor has opened it since the copy was stored
            fresh = {**fresh, **keep, "source_status": status, "reread": "live",
                     "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")}
            fresh["sponsor"] = keep.get("sponsor") or fresh.get("sponsor", "")
            return (fresh, shared), None

        with ThreadPoolExecutor(max_workers=REREAD_WORKERS) as pool:
            out = list(pool.map(one, ranked))
        new = []
        for item, failure in out:
            new.append(item)
            if failure:
                failures.append(failure)
        info["reread_live"] = sum(1 for d, _ in new if d.get("reread") == "live")
        info["reread_stored"] = sum(1 for d, _ in new if d.get("reread") == "stored")
        return new, failures
    return lister, detailer, refresher, info


def _funder_entries():
    try:
        return fl.load()
    except Exception:                                 # an unreadable funders.json: every funder page falls back to its stored text
        return []
