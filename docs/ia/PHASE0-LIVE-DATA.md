# Phase 0: live data through the deployed frontend

**Status: met.** A genuine search ran through the deployed frontend on 6 Dec 2026, and every result traced back to its source. Three items are still open; they are listed under "Not verified" and need the owner's action.

## Evidence

**The search**
| | |
|---|---|
| Run ID | `d76818e39df24156886ad743e5a70aed` |
| Frontend | https://forge-signal-preview.vercel.app |
| Backend | `POST https://forge-signal.onrender.com/api/runs`, status 200 |
| Profile | The fictional example researcher (the recorded profile) |
| Window | 3 months; 14-day internal lead time |
| Access code | None (public search) |

**Sources read**
- Grants.gov: 774 listed, 254 inside the window, 252 full announcements read.
- The funder list: 10 funders.
- The Texas web search: 8 pages, in 52.4 s.
- 10 pages or announcements could not be read.

**Ranking and judging**
- 181 announcements shared no term with the profile and were dropped.
- The top 15 were sent to Claude; 56 more were left out by the 15-judgment cap.
- 9 results were rated: 1 High, 5 Medium, 3 Low.
- No model failures.

**Cost and time**
- Cost: $0.599. This is the server's estimate from reported tokens (41,055 in, 21,732 out).
- Time:
  - 103.5 s on the server, of which judging took 15.4 s;
  - 137.4 s from the browser's point of view (Resource Timing).
- The earlier search, `e29c699c`, ran at a similar size: 8 results, $0.66, 1 min 55 s.

**Traceability** (`verify_run.py`; it reads public pages only and makes no model calls)
- All 9 results match the current Grants.gov record: number, title and deadline.
- Every deadline falls inside the 3-month window.
- Every quoted sentence is found in the announcement or the profile.
- The app's quote validator rejected none.
- All 9 are in an independent re-ranking's top 15, built with the app's own ranking function from a fresh Grants.gov read.
- Compared with the recorded example:
  - every recorded result appears again;
  - two are new: PAR-27-069 and PD-19-127Y.
- One limit: when I copied the response out of the tab, repeated profile quotes were deduplicated. That changes no check.

**Network** (the page's Resource Timing, plus the Render log)
- The page called `/api/health` and `/api/access/check`, then a single `/api/runs`.
- Results, Deadlines and Alert draft then each called only `GET /api/runs/{id}/calendar` for this run. There was no second POST.
- The Render log shows one `POST /api/runs` returning 200 and no errors in that hour.

### The free checks, from the deployed origin
| Check | Result |
|---|---|
| `GET /api/health` from `https://forge-signal-preview.vercel.app` | 200 |
| Preflight from both Vercel origins | 200, with an exact `access-control-allow-origin` (checked with curl) |
| Preflight from another origin (`evil.example.com`) | 400, with no allow header |
| `POST /api/runs` with an invalid body | 422, field errors |
| Wrong server address | The fetch fails |
| The server can't be reached (request blocked in the page) | "The SIGNAL server could not be reached. Your entries are still here." No results are stored and nothing falls back to recorded data. |
| Served `app.js` and `config.js` | No `sk-ant`, `ADMIN_TOKEN`, `FORGE_API_KEY` or `x-api-key`. The config is `{live: true, api: "https://forge-signal.onrender.com"}`. |
| Refreshing Results | Still the live run: 9 rows, same Run ID, no demo strip |
| `?example=recorded` | Shows "Recorded example · Nov 25, 2026" and its own Run ID (`6790215d…`). The stored live run and draft are unchanged. |

## Root cause
The deployed pages could not reach the live backend for two independent reasons:

1. **The Vercel preview was still the demo build.** It served `{live: false, demo: true}`, so `DEMO = !LIVE` sent every search to `demoRun`. Commit `8d67f13` (the live config) had been pushed but never deployed.
2. **Render had no CORS allow-list.** `create_app` adds `CORSMiddleware` only when `FORGE_CORS_ORIGINS` is set, and it wasn't set. The browser's OPTIONS preflight on `/api/runs` therefore fell through to the `StaticFiles` mount at `/`, which answers `405 Allow: GET, HEAD`. It was not a restart, a wrong method or an old deploy.

GitHub Pages (`syaqubsmu.github.io/Forge`) also served the simulated build from `main`.

```mermaid
flowchart LR
  subgraph Before
    A[Vercel preview<br/>live:false] -->|DEMO=true| D[demoRun<br/>simulated results]
    A2[Page with live:true] -->|OPTIONS /api/runs| R1[Render]
    R1 -->|no FORGE_CORS_ORIGINS| S[StaticFiles mount<br/>405 GET, HEAD]
    G[GitHub Pages] --> D
  end
```

```mermaid
flowchart LR
  subgraph After
    V[Vercel<br/>live:true] -->|preflight| C[CORSMiddleware<br/>2 exact origins]
    C -->|POST /api/runs| P[Pipeline]
    P --> GG[Grants.gov list + full text]
    P --> FL[Funder list pages]
    P --> TX[Claude web search<br/>texas.gov, txdot.gov]
    P --> J[Claude judgments<br/>top 15]
    J --> L[(Run log)]
    L -->|run_id, results, counters, source| V
    X["?example=recorded"] -.->|link only| REC[recorded-run.js]
    GP[GitHub Pages] -.->|redirect, after PR #27| V
  end
```

## Changes
| Where | Change | Commit or setting |
|---|---|---|
| Render | Added `FORGE_CORS_ORIGINS=https://forge-signal.vercel.app,https://forge-signal-preview.vercel.app` (exact origins, no wildcard). No other variable changed. | Render environment, "Save and deploy" |
| Frontend (`public/signal/app.js`) | Keeps the server's list of unread pages. States which sources were read and when the Grants.gov list was read. Says coverage may be incomplete when Texas failed or pages were unreadable. No longer claims all sources were "searched". | `02a07bc` (`ux/phase2-architecture`, PR #26) |
| Backend | `grants_gov.listed_at()`, `source.grants_gov_listed_at` and `source_failures` (at most 50) in the live response | `0680ea9` (`live/provenance`, PR #27, open) |
| GitHub Pages | Every page redirects to the same path, query and hash on https://forge-signal.vercel.app | `448f93e` (PR #27, open) |
| Vercel preview repo | Live config | `8d67f13` |
| Vercel preview repo | Pages from `02a07bc` | `f73868d` |
| Vercel deploy | forge-signal-preview.vercel.app deployed with the CLI | `f73868d` |
| Vercel deploy | forge-signal.vercel.app imported from Git | `8d67f13` only; see below |

No limits, caps, access-code rules or billing settings changed.

## Endpoint inventory (`backend/app/main.py`)
| Endpoint | Used by the public pages | Cost |
|---|---|---|
| `GET /api/health` | Each page load (wakes the free instance) | Free |
| `GET /api/notice` | No | Free |
| `GET /api/access/check` | Review step: is a code needed today? | Free |
| `POST /api/runs` | Find funding | Paid: model judgments plus the Texas web search |
| `GET /api/runs/{rid}/calendar`, `.ics`, `.xlsx` | Results, Deadlines, Alert draft and downloads | Free |
| `POST /api/runs/{rid}/email` | No: since revision 3 the Funding brief is copied or downloaded, and nothing is sent | Free |
| `POST /api/pi/search`, `GET /api/pi/{id}/expertise` | No (researcher lookup, not wired into the pages) | Free |
| `/api/admin/*` | No (requires `ADMIN_TOKEN`) | Free |

## Live versus recorded
- **Live is the default.** With `live: true`, nothing reaches `demoRun`, `?demo=1` or `signal.demo`. A failed live search shows a named error and keeps the entries. It never substitutes stored results.
- **The recorded example opens only from its address** (`results.html?example=recorded`). It is labelled "Recorded example" with its date, and it never reads or writes the visitor's search in the tab.
- **Every live search shows its provenance:**
  - its Run ID;
  - when it finished;
  - the three sources it read;
  - when the Grants.gov list was read, or "in the 15 minutes before the search" while the server doesn't report it;
  - any gap in coverage.

## Not verified
The three open items from 6 Dec are resolved; see the re-check below. Not verified: screen-reader (VoiceOver) behaviour on the deployed pages.

## Re-check on merged `main` (`f2327c7`), 7 Dec 2026
**Deployments:**
- Render deployed `f2327c7`;
- both Vercel addresses serve the live-only pages, with no recorded example and no simulated path;
- GitHub Pages redirects to forge-signal.vercel.app.

**The search:**
- Run ID `5526a0be166842c19d8997349382a8e4`, from https://forge-signal.vercel.app with the same fictional profile.
- 10 rated: 1 High, 5 Medium, 4 Low.
- Time: 2 min 2 s in the browser (105.5 s on the server).
- Cost: $0.575 (40,910 tokens in, 20,592 out).

**Sources:**
- Grants.gov: 774 listed, list read at 03:42 UTC.
- The funder list: 10 funders.
- The Texas web search: 8 pages, in 67.3 s.
- 254 announcements in the window; 252 read in full.
- 15 checked by the model; 56 more left out by the cap.

**Traceability** (`verify_run3.py`; public pages only, no model calls):
- All 10 match their Grants.gov record: number, title and deadline.
- Every deadline falls inside the 3-month window.
- Every quote is found in the announcement or the profile.

**Unread pages are now named by source** (`source_failures`):
- wmkeck.org and templeton.org returned 403;
- the CPRIT funding page returned 403;
- 6 CPRIT PDFs were "not a web page";
- 1 CPRIT PDF returned 404.

**Network:**
- One `POST /api/runs`.
- Results, Deadlines and Funding brief each made one `GET /api/runs/{id}/calendar`.
- Refreshing stays on the live run.

**Wording fix:** the funnel step "read in full" counted the 15 checked by the model, although 252 announcements were read in full. It now reads "checked".

## Findings for Phase 1
- **The unread pages are still unnamed.** Both live searches had 10. PR #27 names them in the response; Render's log records only access lines, not source reads.
- **The 15-judgment cap left 56 in-window candidates unrated,** and the funder list and Texas pages compete for those 15 slots. Raising the cap would increase cost and needs approval.
- **Deadlines and Alert draft don't print the Run ID.** Results and the Finished panel do.
- **The "Search started" status stays in the screen-reader live region under the "could not be reached" error.** It is not visible on screen. (Corrected in Phase 1; fixed in R4.)
- **47 Grants.gov listings with no closing date are excluded by default.**
- **BM25 stemming misses some matches** (for example "earli" and "guid").

## Risks
- **Cold start:** the free Render instance sleeps. The first request after idle can take about 50 s, before the search itself.
- **Duration:** a search takes 1.5 to 2.5 minutes in the browser, and the Texas web search is about half of the server time.
- **Cost:** about $0.60 to $0.66 a search. Four public searches a day are allowed, plus any made with access codes.
