# FORGE SIGNAL design loop: final report

The closing report the loop's §23 asks for, covering branch `design/loop` from the baseline `255434b` to `ea0265d` (2026-12-06). **Since then (6 Dec 2026):** the branch was pushed as `signal-redesign/design-loop` and merged into `main` (PR #14, merge 861bb40, owner decision D-23). The redesign now replaces the Nov 21 version at the root and is live at https://syaqubsmu.github.io/Forge/ and /latest/. Commit IDs in this report are the local `design/loop` hashes; see the mapping table below for their copies on `main`. The full per-iteration record is in `DESIGN-REVIEW.md`, and the spec the work is measured against is `DESIGN.md` ("Standard v2" since iteration 8).

**Result in one line:** the quality gates (90 or more, no dimension under 8) are **not met**. Independent review scored iteration 8 at **79.9**; after five fixes from that review the estimate is **80.5**, with brand distinctiveness at 7.5. The loop stops here on its documented stop condition: what is left needs owner decisions (listed in §17), not further refinement passes.

### Local and GitHub commit IDs

The copies on GitHub's `main` were re-authored (noreply author), so the same commits have different IDs there:

| Local (`design/loop`) | On `main` |
|---|---|
| 255434b (baseline) | c56c32d |
| 95d3a9c | 18dfec9 |
| 06ccc6c | c93daf8 |
| b17985a | 92db92c |
| ea0265d | 852cbad |
| d9027f8 | 25d6c19 |
| eae6663 | c41bd03 |

Earlier loop commits were re-authored the same way; `git log main` lists them.

## 1. Baseline versus final score

| Dimension | Weight | Baseline (own scale) | Final (independent review of iteration 8) | Final after fixes (estimate) |
|---|---|---|---|---|
| Visual craftsmanship | 12 | 7 | 8 | 8 |
| Brand distinctiveness | 8 | 8 | 7.5 | 7.5 |
| Typography and hierarchy | 10 | 6.5 | 8 | 8 |
| Colour | 8 | 8 | 8 | 8 |
| Layout and spacing | 10 | 6 | 8 | 8 |
| Information architecture | 8 | 8 | 8.5 | 8.5 |
| Task efficiency | 12 | 7 | 8 | 8 |
| Component consistency | 8 | 6.5 | 7.5 | 8 |
| Responsive | 6 | 5 | 8 | 8 |
| Accessibility | 8 | 7.5 | 8 | 8 |
| Edge states | 6 | 8 | 8.5 | 8.5 |
| Trust and credibility | 4 | 8.5 | 8 | 8.5 |
| **Weighted** | 100 | **70.9** | **79.9** | **80.5** |

**The two scales are not the same scale.** The baseline was scored by me. At iteration 4 a fresh reviewer agent scored the same screenshots 70.5 against my 84.7, so from iteration 5 the gate decision used the stricter independent scale. The baseline was never scored independently, so the true gain on one scale is not known. It is very likely larger than 70.9 → 80.5 suggests, since my scale ran about 14 points high, but that is an inference, not a measurement.

## 2. Iteration by iteration

| Step | Commit | What changed | Score |
|---|---|---|---|
| Baseline | 255434b | Captured 23 states × 9 widths and 32 flows (axe on the 16 at 1440); 22 issues logged | 70.9 (own) |
| 1 Foundation | 46f7b8e | One app shell, type roles, tables reflow before they clip, footer on the viewport bottom, one disclosure chevron, 6 breakpoints instead of 8 | 76.2 (own) |
| 2 Usability | e972fd2 | Evidence first in the detail panel, recovery copy per page, hairline access step, quiet Deadlines links | 77.8 (own) |
| 3 Craft | 56ea734 | For reviewers page brought into the system, banner wrap, no repeated summary line, fit word only (B-19) | 79.9 (own) |
| Guided search + G1–G4 | af397a3 … 45efad7 | Find funding as a four-step guided form with review, draft in the tab, honest processing; then balance, usability, interaction, responsive passes | 81.7 → 83.7 (own) |
| 4 Responsive and a11y | c9e378f | Scroll cue on wide tables, 44 px touch targets on phones, contrast fixes | 84.7 (own); **70.5 independent** |
| 5 Independent critique | fdcfcd1 | Icons on every status, errors in place (recipient, search type, 403), phone results reachable, one group pattern, two button sizes | 74.2 (independent, estimated) |
| 6 | f27f65d | Guided form's first field in the first screen | 74.7 (estimated) |
| 7 Results rework | 95d3a9c | Owner request: one nav level, funnel plus one toolbar, table full width, detail on click | 77.2 (estimated) |
| D-18 | 06ccc6c | Owner decision: funnel figures one size | — |
| About page | b17985a | Owner request: Methodology becomes About, documentation links, unDraw illustrations, Lucide-only icons | — |
| 8 Trust pass | ea0265d | Trust study and Standard v2 spec; source stamp, provenance under the h1, calmer type, one notes list, dated About, linked promises | **79.9 independent**; 80.5 after fixes (estimated) |
| Final report | d9027f8 | This report, the final capture and the gallery | — |
| 1,376 vs 787 | eae6663 | Owner decision: the Results provenance line explains the stored copy against what a search reads | — |
| Merge to `main` | 861bb40 | PR #14 (D-23): the redesign is live at `/` and `/latest/`; `main`'s two-version `deploy.yml` kept (merge d0e1c6c) | — |

## 3. Before and after screenshots

- **Side by side:** `docs/redesign/screenshots/loop/compare/`. Twenty sheets, baseline left and final right, at 1440 and 390: Home, About, Find funding, validation, 502 error, Results, detail, Deadlines, Alert review and For reviewers.
- **Full sets:** `screenshots/loop/baseline/` and `screenshots/loop/final/`, each at all nine widths (1920 to 320) plus flows at 1440 and 390. `final/` is the iteration 8 capture.
- **Focused comparisons:** `guided-compare/` (the old long form against the guided form) and `iteration-08-before/` against `iteration-08/` (the trust pass).

## 4. Page by page

| Page | Baseline | Final |
|---|---|---|
| Home | 96 px hero, stepped figures, a green "Live" dot | Calmer hero (64 px at most), four figures in one size, every "What you can rely on" promise linked to its evidence, plain source stamp |
| Find funding | One long technical form on a narrower container | Four steps (type, details, criteria, review), one decision each; sticky Back / Continue; inline errors; one "Before you search" list; draft kept for the tab |
| Results | Panel opened by itself and squeezed the table; six layers before the first row; two active "Results" | Full-width table; detail on click; the funnel's four steps only; one note; one toolbar row; provenance line under the h1 |
| Results detail | Evidence below the panel fold | Evidence first; panel takes the viewport height on wide screens |
| Deadlines | Wall of blue underlined titles; clipped at 768/900; squeezed next-action column | Ink titles with a quiet underline; stacked below 1024; provenance under the h1 |
| Alert review | Wrong recovery copy after a failed send; recipient error only a red border | Error under the field with an icon; button disabled after recording until something changes |
| About (was Methodology) | Methodology only | What SIGNAL does, how, and the methodology; documentation links (PRD, architecture, boundaries, source); illustrations; last-reviewed date; authority sentence in Limits |
| For reviewers | Off the system (double list markers, striped diagram, 12 px labels) | Shared type, chevrons and hairline tables; document names linked |
| All | Two container systems; footer floating on short pages | One app shell; footer on the viewport bottom; utility strip "FORGE SIGNAL · Federal funding · Pilot release" |

## 5. Components

- **Disclosures:** one chevron (there were three markers).
- **Alerts and status:** one pattern: an icon, a word and a colour, never colour alone. All icons are Lucide (circle-alert, circle-check, circle-help, circle-x).
- **Buttons:** two sizes, 40 px compact on desktop and 44 px on phones.
- **Groups:** one hairline group pattern for Review and the recorded input. The only bordered card in the app is gone.
- **Tables:** stacked cards below 1024 px, and a "Scroll sideways" cue on wide data tables that overflow.
- **Guided form:** option rows, step list and action bar, as specified in `DESIGN.md` §8a.
- **Status chip:** a plain source stamp with no status dot.

## 6. Colour and typography

- **No new colours.** Blue is used for actions, coral only for evidence, red only for errors. Control boundaries now reach 3:1 (`--border-control`). Disabled text moved to 5.72:1.
- **Type:** one scale across all nine pages.
  - h2 had been drawn in 8 size and weight combinations; it now has three roles.
  - No reading text is below 13 px.
  - Funnel figures are one size (D-18).
  - The display scale is calmer (D-19): hero at most 64 px, figures at most 56 px, footer tagline 26 px.
- **Fonts:** Sora and Inter only, from local files.

## 7. UX flows

- **Search:** a guided form with a review step before anything is sent. "Return to review" after an edit. One request per search, even after a double click. The processing view shows elapsed time only; nothing in it is invented.
- **Results to detail:** opens on demand, with focus moving to the panel title. Esc returns to the row.
- **Errors:** each one keeps the engine's message word for word, then says what was saved and what to do next. Entries are always kept.
- **Alert:** a simulated sending flow that stays honest: it says "Alert recorded. No email was sent.", and the button is disabled after recording.

## 8. Edge cases tested

| Case | How |
|---|---|
| 403 access code, 429 rate limit, 503 daily cap, 503 public cap | Real engine responses from scratch-database settings on the harness |
| 503 budget, 503 source, 502 model unavailable, network loss | Fixtures using the engine's own wording; network loss by a Playwright abort |
| Validation: no type chosen, missing fields, abstract over 4,000 characters, mode switch, deep link, refresh, browser Back | `edge.js`, capture states |
| Duplicate submit | One POST after a double click (intercepted) |
| Alert review: empty, bad recipient, unconfirmed, sent, send failure | Flows `live-review-*` |
| No run, empty filter result, recorded vs live | Capture states |

Full matrix: `docs/redesign/GUIDED-SEARCH.md` §3.

## 9. Responsive verification

The final capture covers nine widths (1920, 1440, 1280, 1024, 900, 768, 600, 390, 320): 243 shots with 0 errors.
- Nothing overflows the page at any width.
- `clip.js` finds only the three wide data tables (About and Admin, at 320 and 390), and each carries the scroll cue.
- On phones every touch target is 44 px or more, except the 24 px review checkbox inside its full-width label.
- Short viewports (390×420, 320×400) and 200% zoom keep the focused field clear of the sticky bar.

## 10. Accessibility

- axe (WCAG 2.0 to 2.2, A and AA) finds 0 violations on all 27 capture states and on the 16 flow states at 1440 (the flows are also captured at 390, without axe).
- Focus is visible on every focusable element of the 9 pages, and every input is labelled.
- Under reduced motion there are no transitions.
- After each step, error and run, focus moves to the question, the error message or the results action.
- Errors are tied to their fields with `aria-describedby` and `aria-invalid`.
- **Not done:** a real screen-reader pass with VoiceOver or NVDA. Semantics were checked in the markup and with axe only.

## 11. Functional regression results

| Check | Result at ea0265d |
|---|---|
| pytest | 304 passed, 5 skipped (same as the baseline) |
| `recorded-run.js` sha256 | unchanged (`0b8cac43…`) |
| `backend/`, `config.js`, `.github/` diff against 255434b | empty on `design/loop`. On `main`, merge d0e1c6c kept `main`'s own two-version `deploy.yml` |
| CSP | 0 inline styles or scripts, 0 external resources; outside links only to grants.gov and the project repository |
| Required wording | all present word for word; disclaimer on all 8 pages |
| Request bodies | identical per mode (intercepted); API contract unchanged |
| Downloads (live, harness) | .xlsx and .ics return 200 |
| Console | only the browser's own logs of the 4xx/5xx the error flows simulate |

**Regressions found during the loop and fixed:**
- the Deadlines column was too wide at 1024 (iteration 3);
- the compact footer gap disappeared at 390 (iteration 4);
- an error line shifted the checkbox mid-click (iteration 5);
- old glyph rules turned the eligibility icons into tinted dots (iteration 8).

## 12. Remaining known issues

- **Gates not met.** Brand distinctiveness is 7.5. The independent reviewer reads the app pages as calm but generic. Fixing that is a brand decision (see Q6 in §17).
- **T-9, partly fixed.** A long "Why it matches" pushes the first quote past the bottom of the detail panel, so it has to be scrolled inside the panel.
- **R8-4.** After a 503 budget error, "Find funding" stays the primary action, though trying again cannot help.
- **R8-9.** The header logo moves 120 px between the document pages and the app pages. This is the deliberate "bold front, calm app" boundary, but the reviewer still notices it.
- **R8-10, polish:**
  - mixed date formats;
  - "up to" next to "Up to";
  - raw lowercase values in the calculation table;
  - the no-run page has a visually hidden h1 rather than a visible one.
- **Engine text left as it is:**
  - "Rated Excluded" casing;
  - a raw word stem in one shortlist reason.

## 13. Unverified

- A screen reader (VoiceOver or NVDA).
- The partial-success, zero-candidate and zero-rated result states. The mock model cannot produce them; their wording is unchanged code.
- Any live Grants.gov search. Every run in the loop used the offline replay harness with the mock model, and no paid or billable search was run.
- Real email sending. It is disabled by design, and only the simulated flow was tested.
- Real phones and tablets. Widths and touch were emulated in Playwright.
- Production. During the loop nothing was deployed. On 6 Dec 2026 the merge to `main` (D-23) replaced the Nov 21 version at the root with the redesign; the hosted engine on Render was not redeployed by this work.

## 14. Modified files

| Area | Files |
|---|---|
| Pages | `public/signal/` `index.html`, `match.html` (rewritten as the guided form), `results.html`, `calendar.html`, `review.html`, `about.html`, `technical.html`, `admin/index.html` |
| Style and script | `public/signal/app.css`, `app.js`, `technical.css` |
| Assets (new) | `public/signal/assets/icons/` (9 Lucide icons + ISC licence), `assets/illustrations/` (4 unDraw illustrations, recoloured) |
| Spec and records | `DESIGN.md`, `DESIGN-LOOP.md`, `DESIGN-REVIEW.md`, `docs/redesign/GUIDED-SEARCH.md`, `docs/redesign/FINAL-REPORT.md`, `docs/research/TRUST-STUDY.md`, `docs/brand/BRAND_KIT.md`, `.gitignore` |
| Tools | `docs/redesign/tools/ui-capture.js`, `ui-flows.js` |

**Not touched on `design/loop`:** `backend/**`, `config.js`, `recorded-run.js`, the API, deployment configuration, `.github/**`, and the logo files. (Merge d0e1c6c on `main` kept `main`'s two-version `deploy.yml`.)

**Element IDs:** two IDs on Find funding changed. `#stage` and `#horizon` became radio groups named `stage` and `horizon`, and `app.js` reads them by name. Three IDs that only the old layout used were removed from that page: `runactions`, `src-label` and `sys-status`. Nothing else, and nothing in the backend, refers to any of them.

## 15. Preview

**Live (since 6 Dec 2026, D-23):** https://syaqubsmu.github.io/Forge/ and https://syaqubsmu.github.io/Forge/latest/ (both serve the redesign; the root's `config.js` is `live: false`, so it shows the recorded example only).

**Local:** the replay harness runs at http://127.0.0.1:8773/ on this machine only. It is the real, unmodified backend with a scratch database and the mock model, so a search there is free and goes no further than this machine. Open "Explore an example" for the recorded run.

## 16. Review log

`DESIGN-REVIEW.md` at the repository root holds, for every iteration:
- the evidence, issue table and scores;
- the regressions;
- the owner decisions taken during the loop: B-19, career stage, D-18 and D-19 to D-22;
- the 1,376 vs 787 decision (eae6663).

The merge into `main` (D-23, PR #14) is recorded in the project's decision log and in `DESIGN.md`.

## 17. Recommendations requiring owner approval

1. **Q6, logo and brand direction** (still open). This is the main lever for brand distinctiveness, and the loop never decides it.
2. **Scope line on phones (R8-3).** `DESIGN.md` §8a hides "Federal opportunities from Grants.gov…" on Find funding below 1024 px, while §0.2 asks for scope wherever a search starts. Which rule wins?
3. **Text after the required alert wording.** The dummy-mode note that follows "Alert recorded. No email was sent." may be engine text. Should it stay as it is?
4. **1,376 against 787: decided and done (2026-12-06).** The Results provenance line now says the stored copy holds posted and forecasted announcements and a search reads only the posted ones (787 here), traced to `store.ingest` and the pipeline's status filter. See `DESIGN-REVIEW.md`.
5. **503 budget (R8-4).** Should "Find funding" become secondary after a budget error and the recorded example become primary? That changes behaviour in an error state.
6. **"Update before grading."** This is your note on For reviewers (pilot spend). It is left for you to update or remove.
7. **Corrections route.** By your decision (D-21) no contact is published. Reviewers reach you through the course. Revisit this if the pilot opens to outside users.

## Why the final design is stronger

- **Almost nothing essential is hidden or clipped.** At the baseline the sponsor deadline was cut off on tablets, the evidence sat below the fold, and errors were sometimes only a red border. Now the deadline shows at every width, the evidence comes first, and every error sits where it happened, with an icon and a next step. Two exceptions remain: a long "Why it matches" still pushes the first quote below the detail panel's edge (T-9), and the scope line is hidden on Find funding under 1024 px (R8-3).
- **The search is a conversation, not a form.** Researchers answer one question at a time, see everything on a review step before anything is sent, and keep their entries through every error.
- **One system.** One shell, one type scale, one chevron, one alert pattern, one group pattern and one icon set now run across all nine pages. The baseline had two containers, eight heading treatments and three disclosure markers.
- **Trust comes from evidence, not decoration.** The green "Live" dot, which suggested a real-time health check, is gone. Each result now carries its source and the date it was read, under the page title. The promises on Home link to how they are kept. The About page is dated and states its limits. Nothing is borrowed: no badges, logos, testimonials or invented figures.
- **It was all verified on the real engine.** Each change was checked against the unmodified backend. Tests, API contracts, required wording and the recorded example are identical to the baseline.
