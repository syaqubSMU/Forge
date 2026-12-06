# Baseline comparison: what a person reads without SIGNAL and with it

Counts only, not accuracy. Free: no network, no model call, no spend. The database is opened read-only (`mode=ro`).

**Reproduce:** `cd backend && python scripts/baseline_comparison.py --db <stored copy> --today 2026-11-25` (SQLite file; same rules as the engine: posted status, deadline 0 to 91 days from the run date, BM25 from `app/retrieval.py`, cap 15 judged).

**Profile:** the exact three research areas of the recorded run (run `6790215d...`): *Cancer early detection and biomarkers; Tumor imaging and image-guided therapy; Artificial intelligence for cancer imaging and pathology*. Figures for any other profile will differ.

**Data:** the LOCAL stored copy ingested 25 Nov 2026 (1,376 records, all with full text; 787 posted). It is not the hosted copy (hosted: ingested 4 Dec; figures to be supplied by the PM). Counts on the hosted copy will differ.

## Method
1. Window: posted records with a deadline within 3 months of the run date.
2. A person's search: a word typed into title + description, matched as lowercase text (so "cancer" also matches inside longer words). One distinctive word, then two.
3. SIGNAL: BM25 over title and text against the research areas. Records sharing no term with the areas are never judged. The model sees only the top 15 of the overlapping records.
4. "Mention eligibility": text (title, description, eligibility field) contains "eligible" or "eligibility", so a person must read it for conditions.

## Counts, window of 25 Nov 2026 (matches the recorded run's counters)
| Step | Records |
|---|---|
| Posted, deadline inside the window | 253 |
| A person types `cancer` | 14 (all 14 mention eligibility) |
| A person types `cancer AND imaging` | 2 (both mention eligibility) |
| SIGNAL: no term overlap with the research areas, never judged | 192 |
| SIGNAL: records overlapping the areas | 61 |
| SIGNAL: judged by the model (top 15 by BM25) | 15 (13 mention eligibility) |
| SIGNAL: overlapping, ranked lower, **not judged** | 46 |

**SIGNAL does not read the other 46.** The 15 are the best BM25 matches, not a complete answer, and a record ranked 16th or lower can be a fit. The recorded run on this profile (a different date and window from the counts above) showed 7 results and excluded 8, of 15 judged. Run on 5 Dec the same method gives a window of 222, 164 with no overlap, 58 overlapping, 15 judged and 43 not judged.

What the table says: a person who types one distinctive word reads 14 records, with 2 for two words, and may miss fits that use other words (for example a profile area such as "pathology" or "biomarkers" never typed). SIGNAL checks 15 chosen from 61 overlapping, shows the quoted evidence, and reports eligibility with a quote or as 'Needs verification'. These are counts of records to read; no percent-fewer-records figure is claimed and none should be quoted.

## Limits (read before quoting)
There are no human labels, so this shows how many records are read, not which are right: the person's two-word search may include records SIGNAL ranks lower, and the reverse. There is no timed study, so no minutes are claimed. The search rows are what we imagine a person types; a person may type differently. The "eligib*" word test is crude (a record can mention eligibility trivially). Only 15 of 61 overlapping records are judged, which is a limit of SIGNAL, not of the baseline. The figures come from one local copy, one date and one profile.
