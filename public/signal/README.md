# FORGE SIGNAL interface

Static pages served at the site root by `.github/workflows/deploy.yml`. Scope: `docs/PRD_v0.2.md`.

| File | Page |
|---|---|
| `index.html` | Home: what SIGNAL is and is not |
| `match.html` | Find funding: the four-step guided search, review, processing |
| `results.html` | Screened opportunities, quotes, "How this fit was calculated" |
| `calendar.html` | Deadlines: sponsor and internal deadlines, with exports |
| `review.html` | Funding brief: editable text built from the High and Medium results, copied or downloaded; nothing is sent |
| `how-it-works.html` | How it works: how a search works, how fit is rated, evidence and eligibility, what people decide |
| `about.html` | About: what SIGNAL does, limits, data handling, pilot status, documentation |
| `technical.html` | For reviewers: technical documentation |
| `admin/index.html` | Administrator: health, access, notice |
| `settings.html` | Redirects to `admin/` |
| `app.css` | Design tokens (mirrors `lib/tokens.ts`) and components |
| `app.js` | Shared rendering; takes the API response shape from `backend/app/pipeline.py` |

**Connected (6 Dec 2026).** With `live: true`, the default, the pages call the engine's API for searches and exports. GitHub Pages redirects to https://forge-signal.vercel.app.

Design carries forward the earlier SIGNAL build (git `55cca27`): navy hero with the explainer
video, alternating bands, the numbered flow that marks **human-decision steps** in `--human`, the
two-column comparison, the navy pull quote, and the Explorer's search-filter-chip interaction, now
on Results. Palette stays the PRD brand; contrast on the navy ground was measured, not assumed
(coral 6.01:1, body text 12.85:1, muted 8.82:1 — all pass AA; coral is 2.68:1 on white, so on light
grounds it is only ever coral-ink).

Accessibility is a build constraint, not a later pass: semantic landmarks, skip link, visible
focus, keyboard-operable disclosures and filter chips, a video control that respects
`prefers-reduced-motion`, and status never signalled by colour alone (every badge carries words).
Verified at 1280, 768 and 360px: no console errors, no horizontal scrolling, one `h1` per page,
every control labelled, no dead links.

The earlier prototype (Workbench, Prompt Builder, Explorer) was removed per decision D2 in the PRD.

## V1 design system (25 Nov 2026)
Direction and rationale: `docs/BRAND_UX_DIAGNOSIS_AND_DIRECTION.md`; page-by-page findings and test script: `docs/UX_IMPROVEMENT_PLAN.md`.
- The supplied FORGE SIGNAL logo (orange signal arcs) is used as supplied: `assets/forge-signal-logo-white.svg` in the header and `-navy.svg` for light grounds; `-dark-bg` and `-light-bg` are the original files with backgrounds; `forge-signal-icon.svg` is the arcs only, used as the favicon. Transparent versions only have their empty margin cropped.
- Colour roles: Trust Blue for action and focus; coral for one accent button (the logo keeps its own orange, #F28C28; the two oranges should be unified later); plum (`--human`) only where a person decides; brown (`--stop`) for errors. No red.
- Task pages use `.pagehead` and a four-step indicator; only Home and About use `.hero`.
- Shared components: `.status` (wait, error, none), `details.evidence`, `.yourcheck`, `.steps4`, spacing scale `--s1`..`--s8` and `.mt1`..`.mb3` utilities instead of inline styles.
- Settings is a small gear icon in the header (admin preview).
- The Home explainer video is a placeholder; a new one will replace it.


## Live data only

The pages show results from a live search made in the same tab. There is no sample or simulated data: with `config.js` at `live:false` (no engine), Find funding says live search is not connected. The one exception, approved by the owner on 7 Dec 2026, is a single saved real run: `recorded-walkthrough.json`, a copy of one live search made on 7 Dec 2026 (Grants.gov, the funder list and the Texas web search) for a fictional researcher. It is linked only from Find funding ("See a recorded walkthrough"), opens at `results.html?example=recorded`, is read-only, makes no engine call, wears a label on every page of that view, and shows deadlines as recorded ("as of 7 Dec 2026"). Deadlines and the Funding brief are not part of it. The source JSON also lives in `docs/recorded-run/`.
