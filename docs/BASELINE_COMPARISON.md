# Baseline comparison: what a person reads without SIGNAL and with it

Counts only, not accuracy. Free: no network, no model call, no spend. Read-only on the stored copy.

**Reproduce:** `cd backend && python scripts/baseline_comparison.py --db <stored copy> --today 2026-12-05` (SQLite file; same rules the engine uses: posted status, deadline within 3 months, BM25 from `app/retrieval.py`, cap 15 judged).

**Data:** the local stored copy, ingested 25 Nov 2026: 1,376 records, all with full text (787 posted, 589 forecasted). The engine reads posted records only. **Hosted engine: I do not hold its figures** (no hosted calls; I have no admin access). `GET /api/admin/environment` does not list record counts; the stored-copy status endpoint or a read of the hosted `opportunities` table gives them. The local and hosted copies were both ingested from the same Grants.gov list, but not necessarily on the same day, so the counts below are for the local copy only.

## Method
1. Window: posted records with a deadline 0 to 91 days from the run date (3 months; the engine's rule). Run date 5 Dec 2026: **222** records. As of the copy's date, 25 Nov: 253.
2. Keyword rule (ours): the content words of the three research areas (joining words removed), matched as lowercase text in title + description. "Any" = at least one word. "All" = every word of at least one single area. "Phrase" = a whole area sentence appears verbatim.
3. SIGNAL: BM25 over title and text against the areas; records with no overlap are never judged; the top 15 go to the model (production cap).
4. "Mention eligibility": text (title, description, eligibility field) contains "eligible" or "eligibility", i.e. a person must read it for conditions.

## Counts (window: 5 Dec 2026, 222 records)
| | Example A (cancer / imaging) | Example B (ML / health data) |
|---|---|---|
| Keyword filter, any word | 159 | 188 |
| ...of which mention eligibility | 122 | 146 |
| Keyword filter, all words of one area | 1 | 0 |
| Exact area phrase | 0 | 0 |
| SIGNAL: records with any BM25 overlap | 157 | 185 |
| SIGNAL: records judged by the model | 15 | 15 |
| ...of which mention eligibility | 14 | 12 |

**What a person reads:** without SIGNAL, 159 or 188 records, of which 122 or 146 need an eligibility read, to find the few that fit (a stricter filter returns 0 or 1, so a person must use the loose one). With SIGNAL: 15 records are checked by the model, and the person reads the rated results with quoted evidence (the recorded run on a different profile returned 7 results and 8 excluded of 15 judged; the PM's note says 9 results: I could not confirm that figure from my records). At the 25 Nov window the same method gives 176 / 212 keyword hits and 15 judged.

## Limits (read before quoting)
There are no human labels, so this says how many records must be read, not which were right; a keyword filter might include records SIGNAL ranks lower, and the reverse. There is no timed study of a person reading, so no minutes are claimed. The keyword rule is ours: a person might search smarter (phrases, one distinctive word, funder lists), and common words such as "data", "science", "methods", "health" and "research" inflate the any-word count. The "eligib*" word test is crude (a record can mention eligibility trivially). BM25 shortlists are a ranking of 157 and 185 overlapping records, from which the model sees only 15, so records ranked 16 and below are not judged. The figures come from one copy on one date and one pair of example profiles; they are a baseline for the argument that a model is needed to check fit and eligibility, not proof of accuracy.
