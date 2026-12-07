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

## Recorded walkthrough

Live results come from a search made in the same tab. One recorded real run (7 Dec 2026, fictional example researcher) is linked from Find funding as `results.html?example=recorded` and is labelled as recorded on every view; its source is `recorded-walkthrough.json`.

## Colour palette (Trust Blue + coral, restored 7 Dec 2026)

One palette, written once in `:root` of `app.css`. It is the brand-kit system (`docs/brand/BRAND_KIT.md`, `DESIGN.md`): Trust Blue for action, coral for evidence only, cool neutrals, Sora headings and Inter body text. Nothing outside `:root` and the print blocks names a colour. Contrast is WCAG 2.x, measured.

| Token | Hex | Use | Contrast |
|---|---|---|---|
| --action | #244B70 | Trust Blue. Every filled button, links, selected controls, focus ring | 9.07 with white text; 8.3 on --bg |
| --action-hover / --action-press | #1B3A58 / #152E46 | Button hover and pressed | 11.7 / 13.9 with white text |
| --action-tint / --action-tint-2 | #EAF0F6 / #D6E2EE | Selected or hovered backgrounds, borders of selected items | 7.9 / 6.9 for Trust Blue text |
| --navy | #213159 | Logo navy. The logo and the home headline's first sentence | 11.7 on --bg |
| --sky / --sky-2 | #DCEBF8 / #A9CDEE | Home hero only: a soft diagonal wash, page colour to sky. No circles | background only |
| --coral-hover | #F09A7E | Hover of the one coral button (home hero Find funding, ink text) | ink 7.3 on it; ink on --coral 5.95 |
| --coral | #E98262 | Evidence marks (the rule beside a quoted sentence, the underline under matched words, the evidence dot), the underline under "sentence" in the home headline, and the one home call to action (coral fill, ink text). Never text, never any other button | 2.68 against white: a decorative mark, always paired with a text label in coral-ink |
| --coral-ink | #B23B2A | The only coral that may be text (the "Confirmed" evidence label) | 5.4 on --bg; 5.9 on white; 5.3 on --coral-tint |
| --coral-tint | #FCEFEA | Quiet background behind coral-ink text | see --coral-ink |
| --success / --warning / --error | #244B70 / #B23B2A / #A3261F | No green, brown or amber: positive status is Trust Blue, "check this" is coral-ink, errors red. Always a word plus an icon, never a button | 9.1 / 5.9 / 7.4 on white |
| --info | #244B70 | Information notes (with --info-bg #EAF0F6) | 9.07 on white |
| Neutrals | --bg #F2F5F9, --surface #FFFFFF, --sunk #E9EEF4, --fg #18232D, --fg-2 #2E3A45, --fg-3 #56616D, borders #DDE4EC to #7A8696 | Page (a cool blue-grey tinted from Trust Blue), cards, text, rules | --fg 14.6, --fg-2 10.6, --fg-3 5.8 on --bg; control border 3.4 on --bg, 3.7 on white |

Type: Sora (headings) and Inter (body), both self-hosted variable woff2 under the SIL Open Font License (`assets/fonts/OFL-*.txt`); identifiers use the system monospace.

Rules: the primary action is Trust Blue, one per view; the home hero's Find funding is the one coral button. Coral is otherwise evidence only. Type stays restrained: no text is larger than 38 px; page titles are ink. There is no green, brown or amber anywhere. The logo files keep their own colours. Print blocks (`@media print` in `app.css` and `technical.css`) use plain black and white for paper: that is the one documented exception to "no colour outside `:root`", and `backend/tests/test_pages_consistency.py` checks both.
