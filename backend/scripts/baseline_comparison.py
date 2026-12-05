"""Free baseline: what a person reads with a plain keyword filter versus SIGNAL's shortlist, from the STORED copy.
No network, no model call, no spend. Read-only on the database.
  python scripts/baseline_comparison.py --db forge.db [--today 2026-12-05]
Counts only; this is not an accuracy measure."""
import argparse, json, os, re, sqlite3, sys
from datetime import date
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from app import retrieval
from app.pipeline import rank_candidates
from app.sources import grants_gov as gg

# The EXACT three research areas of the recorded run (run 6790215d...), so the counts compare with its counters.
# Any other profile gives different figures.
AREAS = ["Cancer early detection and biomarkers", "Tumor imaging and image-guided therapy",
         "Artificial intelligence for cancer imaging and pathology"]
# What a person would realistically type: one distinctive word, then two.
REALISTIC = [("cancer",), ("cancer", "imaging")]


def load(db_path, status="posted"):
    c = sqlite3.connect("file:" + os.path.abspath(db_path) + "?mode=ro", uri=True); c.row_factory = sqlite3.Row
    rows = c.execute("SELECT * FROM opportunities WHERE LOWER(status)=? AND detail IS NOT NULL", (status,)).fetchall()
    out, total = [], c.execute("SELECT COUNT(*) FROM opportunities").fetchone()[0]
    for r in rows:
        d = json.loads(r["detail"]); d["close_date"] = date.fromisoformat(d["close_date"]) if d.get("close_date") else None
        d["source_record_id"] = r["source_record_id"]; out.append(d)
    return out, total, c.execute("SELECT COUNT(*) FROM opportunities WHERE detail IS NOT NULL").fetchone()[0]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--db", required=True); ap.add_argument("--today", default=None)
    a = ap.parse_args(); today = date.fromisoformat(a.today) if a.today else date.today()
    recs, total, with_text = load(a.db)
    window = gg.shortlist(recs, horizon_months=3, include_undated=False, limit=None, today=today)
    print(f"stored records: {total}; with full text: {with_text}; posted with full text: {len(recs)}; "
          f"posted, deadline inside 3 months of {today}: {len(window)}")
    text = lambda d: ((d.get("title") or "") + " " + (d.get("description") or "")).lower()
    full = lambda d: " ".join(x for x in (d.get("title"), d.get("description"), d.get("eligibility_text")) if x).lower()
    elig = lambda d: re.search(r"\belig(ible|ibility)\b", full(d)) is not None
    print("research areas:", "; ".join(AREAS))
    for words in REALISTIC:
        hits = [d for d in window if all(w in text(d) for w in words)]
        print(f"  person types {' AND '.join(words)!r} (title+description): {len(hits)}  (mention eligib*: {sum(map(elig, hits))})")
    ranked, not_judged, no_overlap = rank_candidates(window, {"lanes": AREAS}, 15)
    print(f"  SIGNAL: window {len(window)}; no term overlap {no_overlap}; overlapping {len(window) - no_overlap}; "
          f"judged by the model {len(ranked)} (mention eligib*: {sum(elig(d) for d, _ in ranked)}); overlapping but not judged {not_judged}")


if __name__ == "__main__":
    main()
