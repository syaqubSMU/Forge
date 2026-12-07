# FORGE SIGNAL

SIGNAL finds current funding opportunities for a researcher. It reads three sources: Grants.gov, a list of funder pages and a Texas state web search. Claude checks how well each one fits and quotes the source for every claim. A person verifies eligibility and decides what to do.

**Try it:** https://forge-signal.vercel.app

## What's here
| Folder | What it is |
|---|---|
| `public/signal/` | The pages: Home, Find funding, Results, Deadlines, Funding brief, How it works, About, Technical ([README](public/signal/README.md)) |
| `backend/` | The engine (FastAPI): sources, ranking, Claude judgments, quote checks, deadlines, run log ([README](backend/README.md)) |
| `docs/` | Product, design and evaluation documents, including the live-data evidence in `docs/ia/PHASE0-LIVE-DATA.md` |
| `demo/` | A separate class demo |

## How it runs
- **Pages:** static files on Vercel (https://forge-signal.vercel.app). The old GitHub Pages address redirects there.
- **Engine:** https://forge-signal.onrender.com, on Render's free plan. The first request after it has been idle can take about 50 s.
- **A search:** about 2 minutes and about $0.60 in model costs. Four public searches a day are allowed.

Every result comes from a live search: there is no recorded or sample data in the pages.

## Run the tests
```bash
cd backend && python -m pytest -q
```
See `backend/README.md` for setup and the environment variables (no secrets are stored in this repository).
