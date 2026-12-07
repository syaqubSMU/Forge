"""Retrieval acceptance check (no model call, no spend, read-only): for a profile and a list of opportunity numbers that are
known to be relevant, where does each one rank in REGISTRY retrieval and in LIVE retrieval, and what is recall@15?

  python scripts/retrieval_acceptance.py --db forge.db --lane "Cancer early detection" --lane "Tumor imaging" \
         --numbers PAR-25-001,RFA-CA-26-004 [--today 2026-12-07] [--k 15] [--json]
  (or --profile profile.json with {"lanes": [...]}, and --numbers-file numbers.txt, one per line)

Both rankings use the engine's own BM25 (app/retrieval.py) over the STORED copy, so the comparison is exact for the same copy:
  registry  every stored record still on the sponsor's list, posted and forecasted, and every stored funder page; no deadline gate; records with no term overlap are not ranked
  live      what the live path would rank from the same copy: posted records whose deadline is within the window (--months, default 3),
            plus funder pages; forecasts and records with later or no deadlines are outside it
A number that is not in the stored copy cannot be retrieved by registry retrieval at all: the report says so (that is the coverage gap
to fix by ingesting, not a ranking problem). The database is opened read-only; the live candidate set is the stored copy, not a fresh pull."""
import argparse, json, os, sqlite3, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import retrieval
from app.pipeline import rank_candidates
from app.sources import grants_gov as gg
from app.sources.registry import stale_cutoff


def load_all(path):
    uri = path if "://" in path else "file:" + os.path.abspath(path) + "?mode=ro"
    if "://" in path:                                        # hosted Postgres: read only these columns through the app's own driver
        from app.db import Database
        db = Database(path)
        rows = db.q("SELECT source_record_id, source_system, number, status, detail, detail_at, listed_at FROM opportunities WHERE detail IS NOT NULL")
        return [dict(r) for r in rows]
    c = sqlite3.connect(uri, uri=True); c.row_factory = sqlite3.Row
    return [dict(r) for r in c.execute("SELECT source_record_id, source_system, number, status, detail, detail_at, listed_at FROM opportunities WHERE detail IS NOT NULL")]


def details_of(rows):
    out = []
    for r in rows:
        d = json.loads(r["detail"])
        d["close_date"] = date.fromisoformat(d["close_date"]) if d.get("close_date") else None
        d["source_record_id"], d["number"] = r["source_record_id"], r["number"] or d.get("number", "")
        d["status"], d["source_system"], d["listed_at"] = r["status"], r["source_system"], r["listed_at"]
        out.append(d)
    return out


def ranking(details, profile):
    """Full BM25 order (best first) of the records that share a term with the profile."""
    ranked, _, _ = rank_candidates(details, profile, len(details) or 1)
    return [d["source_record_id"] for d, _ in ranked]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--db", default=os.environ.get("FORGE_DB", "forge.db"))
    ap.add_argument("--lane", action="append", default=[]); ap.add_argument("--profile")
    ap.add_argument("--numbers", default=""); ap.add_argument("--numbers-file")
    ap.add_argument("--today"); ap.add_argument("--months", type=float, default=3); ap.add_argument("--k", type=int, default=15)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    lanes = a.lane or (json.load(open(a.profile))["lanes"] if a.profile else [])
    numbers = [n.strip() for n in a.numbers.split(",") if n.strip()] + ([l.strip() for l in open(a.numbers_file) if l.strip()] if a.numbers_file else [])
    if not lanes or not numbers:
        print("need at least one --lane (or --profile) and one number (--numbers or --numbers-file)", file=sys.stderr); return 2
    today = date.fromisoformat(a.today) if a.today else date.today()
    profile = {"lanes": lanes}
    details = details_of(load_all(a.db))
    newest = max((d["listed_at"] for d in details if d["source_system"] == "Grants.gov" and d["listed_at"]), default=None)
    cutoff = stale_cutoff(newest)
    registry_set = [d for d in details if (d["status"] or "").lower() in ("posted", "forecasted")
                    and (d["source_system"] != "Grants.gov" or not cutoff or (d["listed_at"] or "") >= cutoff)]   # records no longer on the sponsor's list are not ranked
    live_set = [d for d in gg.shortlist([d for d in registry_set if (d["status"] or "").lower() == "posted"], a.months, include_undated=False, limit=None, today=today)]
    live_set += [d for d in registry_set if d["source_system"] != "Grants.gov" and d not in live_set]          # funder pages are always candidates
    orders = {"registry": ranking(registry_set, profile), "live": ranking(live_set, profile)}
    by_number = {}
    for d in registry_set:
        by_number.setdefault(d["number"], d)
    rows, hit = [], {"registry": 0, "live": 0}
    for n in numbers:
        d = by_number.get(n)
        row = {"number": n, "in_stored_copy": d is not None}
        for mode in ("registry", "live"):
            if d is None:
                row[mode] = "not in the stored copy"
            else:
                order = orders[mode]
                if d["source_record_id"] in order:
                    rank = order.index(d["source_record_id"]) + 1
                    row[mode] = rank
                    hit[mode] += rank <= a.k
                elif mode == "live" and d not in live_set:
                    row[mode] = f"outside the live window (status {d['status']}, deadline {d['close_date'] or 'not stated'})"
                else:
                    row[mode] = "no term overlap with the profile (never ranked)"
        rows.append(row)
    out = {"stored_records_ranked": {"registry": len(registry_set), "live": len(live_set)}, "k": a.k, "numbers": len(numbers), "today": str(today),
           "lanes": lanes, "per_number": rows, f"recall_at_{a.k}": {m: round(hit[m] / len(numbers), 3) for m in hit}, "hits": hit}
    if a.json:
        print(json.dumps(out, indent=2, default=str)); return 0
    print(f"profile: {'; '.join(lanes)}\nrecords ranked: registry {len(registry_set)}, live {len(live_set)} (stored copy as of {today}); k={a.k}")
    print(f"{'number':<22}{'registry rank':<46}live rank")
    for r in rows:
        print(f"{r['number']:<22}{str(r['registry']):<46}{r['live']}")
    print(f"recall@{a.k}: registry {hit['registry']}/{len(numbers)}  live {hit['live']}/{len(numbers)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
