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
on Results. Palette (as of 25 Nov; the current one is the table at the end of this file): contrast on the navy ground was measured, not assumed
(coral 6.01:1, body text 12.85:1, muted 8.82:1 — all pass AA; coral is 2.68:1 on white, so on light
grounds it is only ever coral-ink).

Accessibility is a build constraint, not a later pass: semantic landmarks, skip link, visible
focus, keyboard-operable disclosures and filter chips, a video control that respects
`prefers-reduced-motion`, and status never signalled by colour alone (every badge carries words).
Verified at 1280, 768 and 360px: no console errors, no horizontal scrolling, one `h1` per page,
every control labelled, no dead links.

The earlier prototype (Workbench, Prompt Builder, Explorer) was removed per decision D2 in the PRD.

## Design system (current, 7 Dec 2026)
Earlier direction and findings, kept for history (the 25 Nov build): `docs/BRAND_UX_DIAGNOSIS_AND_DIRECTION.md`, `docs/UX_IMPROVEMENT_PLAN.md`. Where they disagree with this section, this section is right.
- Logo: `assets/forge-signal-logo.svg` (navy wordmark, blue arcs, coral dot) in the header and footer; `forge-signal-icon.svg` is the favicon.
- Colour: one palette in `:root` of `app.css`, from the logo. The table at the end of this file lists every token, its hex and its contrast. Primary action = logo blue; secondary buttons = blue outline; the coral button (`.btn.accent`) is for downloads and the recorded walkthrough; status words only are green, amber or red, never on a button.
- Pages: Home (marketing shell), Find funding (a four-step wizard), Results, Deadlines and Funding brief (the workspace shell, for the search made in this tab), How it works, About, Technical documentation, Admin. One saved real walkthrough (see Live data only).
- Shared components: `.status` (wait, error, none), `details.evidence`, `.btn` (`.secondary`, `.accent`), spacing scale `--s1`..`--s12` and `.mt1`..`.mb3` utilities instead of inline styles. No inline style or script anywhere (CSP).
- Home: the 30-second silent explainer video sits beside the headline; it starts only if the visitor has not asked for reduced motion, and a pause button stays on the video (WCAG 2.2.2).

## Live data only

The pages show results from a live search made in the same tab. There is no sample or simulated data: with `config.js` at `live:false` (no engine), Find funding says live search is not connected. The one exception, approved by the owner on 7 Dec 2026, is a single saved real run: `recorded-walkthrough.json`, a copy of one live search made on 7 Dec 2026 (Grants.gov, the funder list and the Texas web search) for a fictional researcher. It is linked only from Find funding ("See a recorded walkthrough"), opens at `results.html?example=recorded`, is read-only, makes no engine call, wears a label on every page of that view, and shows deadlines as recorded ("as of 7 Dec 2026"). Deadlines and the Funding brief are not part of it. The source JSON also lives in `docs/recorded-run/`.

## Colour palette (7 Dec 2026)

One palette, written once in `:root` of `app.css`, derived from the logo (navy #213159, blue #3D6098, coral #F04B4C). Nothing outside `:root` and the print blocks names a colour. Contrast is WCAG 2.x, white or the stated colour as the text.

| Token | Hex | Use | Contrast |
|---|---|---|---|
| --navy | #213159 | Logo navy. Hover for the primary button, links on hover, dark headings where used | 12.7 with white text |
| --action | #3D6098 | Logo blue. Every filled button, links, selected controls, focus ring | 6.3 with white text; 6.0 on --bg; 6.3 on white |
| --action-hover | #213159 | Button hover (the navy) | 12.7 with white text |
| --action-press | #182444 | Button pressed (a darker navy) | 15.3 with white text |
| --action-tint | #E8EDF5 | Selected or hovered backgrounds; navy text on it | 10.8 for navy text; 5.4 for blue text |
| --action-tint-2 | #D3DDEE | Stronger tint (borders of selected items, hover on tints) | 9.3 for navy text; 4.6 for blue text |
| --coral | #F04B4C | Logo coral. Marks only: an evidence rule, underline or dot beside quoted source text, a focus ring, an active marker. Never a fill behind text, never text | 3.6 against white (graphics need 3.0); white text on it fails (3.6), navy text on it fails (3.5) |
| --coral-action | #D63A3F | Deeper logo coral. The second kind of button: coral fill (`.btn.accent`, white text) for downloads; coral fill for "See a recorded walkthrough" too | 4.6 with white text; 6.2 for coral-ink on white |
| --coral-action-hover / --coral-action-press | #B8282B / #9A2026 | Coral button hover and press | 6.2 / 8.1 with white text |
| --coral-ink | #B8282B | The only coral that may be text | 5.9 on --bg; 6.2 on white; 5.5 on --coral-tint |
| --coral-tint | #FDEDED | Quiet background behind coral-ink text | see --coral-ink |
| --success / --warning / --error | #1F6B4A / #7A5200 / #A3261F | Status words, always with an icon and never a button | 6.4 / 6.9 / 7.4 on white (each with its own tint) |
| Neutrals | --bg #FAF9F6, --surface #FFFFFF, --fg #1C2321, --fg-2 #373D3A, --fg-3 #5C605A, borders #E7E3DB to #8A8378 | Page, cards, text, rules. Unchanged | --fg 15.2 on --bg; --fg-3 6.1 on --bg |

Rules: the primary action is the logo blue, one per view (Find funding, Find opportunities, Continue). Secondary buttons are a blue outline. Downloads and other actions that move the person on are the coral button (`.btn.accent`, the deeper coral with white text). The pure logo coral is for marks, never behind text. Green appears only in status words (Eligible, Responding, a completed check), never on anything that can be pressed. Print blocks (`@media print` in `app.css` and `technical.css`) use plain black and white for paper: that is the one documented exception to "no colour outside `:root`", and `backend/tests/test_pages_consistency.py` checks both.
