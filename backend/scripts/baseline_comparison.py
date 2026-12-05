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

PROFILES = {
    "A": ["Cancer early detection and biomarkers", "Tumor imaging and image-guided therapy",
          "Translation of imaging and data science methods into clinical tools"],
    "B": ["Machine learning for medical imaging", "Data science methods for health records",
          "Health equity and community-based research"],
}
GENERIC = {"and", "for", "of", "into", "the", "methods", "science", "data"}   # words too common to be a keyword rule on their own


def keywords(areas):
    """The plain keyword rule: every word of the areas, lower-cased, without joining words (and, for, of, into)."""
    out = []
    for a in areas:
        for w in re.findall(r"[a-z]+", a.lower()):
            if w not in {"and", "for", "of", "into", "the"} and w not in out:
                out.append(w)
    return out


def load(db_path, status="posted"):
    c = sqlite3.connect(db_path); c.row_factory = sqlite3.Row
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
    for name, areas in PROFILES.items():
        kws = keywords(areas)
        text = lambda d: ((d.get("title") or "") + " " + (d.get("description") or "")).lower()
        full = lambda d: " ".join(x for x in (d.get("title"), d.get("description"), d.get("eligibility_text")) if x).lower()
        any_hit = [d for d in window if any(k in text(d) for k in kws)]
        all_area = [d for d in window if any(all(k in text(d) for k in keywords([ar])) for ar in areas)]
        phrase = [d for d in window if any(ar.lower() in text(d) for ar in areas)]
        elig = lambda d: re.search(r"\belig(ible|ibility)\b", full(d)) is not None
        ranked, _, no_overlap = rank_candidates(window, {"lanes": areas}, 15)
        bm25_pos = len(window) - no_overlap
        print(f"\nExample {name}  keywords: {', '.join(kws)}")
        print(f"  keyword filter, ANY word in title/description: {len(any_hit)}  (mention eligib*: {sum(map(elig, any_hit))})")
        print(f"  keyword filter, ALL words of at least one area: {len(all_area)}  (mention eligib*: {sum(map(elig, all_area))})")
        print(f"  exact area phrase in title/description: {len(phrase)}")
        print(f"  BM25 records with any overlap: {bm25_pos}; judged by the model (cap 15): {len(ranked)}"
              f"  (mention eligib*: {sum(elig(d) for d, _ in ranked)})")


if __name__ == "__main__":
    main()
