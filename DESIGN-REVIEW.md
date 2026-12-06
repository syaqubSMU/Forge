# FORGE SIGNAL design review log

The refinement loop's working record (`DESIGN-LOOP.md` §17). The spec it measures against is `DESIGN.md`, which stays stable. Scores are internal diagnostic judgments made from rendered screenshots and scripted checks. They are not user research, stakeholder approval or accessibility certification. Anything that could not be exercised is marked **Unverified**.

**Environment.** Branch `design/loop`, cut from `design/distinct` (255434b), with one commit per iteration. Pages are served by the offline replay harness on `127.0.0.1:8773`. It runs the real, unmodified backend from this working copy with a scratch SQLite database, the "mock" adapter replaying the recorded run's factor values and quotes, and no network calls. The 8772 preview was not used for any search.

**Evidence tools** (all in the repo or the session scratchpad):

| Tool | What it does |
|---|---|
| `docs/redesign/tools/ui-capture.js` | 23 page states × 9 widths at the baseline (27 states, 243 shots, from the guided search on) (1920, 1440, 1280, 1024, 900, 768, 600, 390, 320), plus axe (WCAG 2.2 A/AA tags) at 1440. The 502 state is a fixture using the engine's own wording. |
| `docs/redesign/tools/ui-flows.js` | Live-mode flows on the harness: search → done → results → detail → calendar → .xlsx/.ics download check → review (empty, bad recipient, no confirmation, sent, send failure). Engine errors come from real scratch-DB settings: 403 access code, 429 rate limit, 503 daily cap, 503 public cap. Budget, source-down, 502 and network loss are fixtures using the engine's own wording. Runs at 1440 and 390, with axe at 1440. |
| Scratchpad `overflow.js`, `clip.js`, `focus.js`, `kbd2.js`, `checks.sh` | Page overflow at 7 widths; tables hiding content; a tab pass on 9 pages checking for a visible focus indicator, input labels and reduced-motion durations; keyboard path results → detail → Esc; pytest, recorded-run sha256, guard diff, CSP grep and required wording. |

**Screenshot storage.** `baseline/` and `final/` are committed at all 9 widths. Intermediate iterations commit 1440, 768 and 390 plus flows; the other widths stay on disk only (`docs/redesign/screenshots/loop/.gitignore`). Each capture set is about 100 MB.

---

## Baseline (2026-12-06, commit 255434b)

**Scope.** Every active page and state:
- Home, Find funding (researcher, project and keywords modes; advanced; validation; processing; 502; recorded input)
- Results (recorded, detail, evidence, filter-empty, fixture-live, no-run, live)
- Deadlines (recorded, live, exports)
- Alert review (recorded, live, five send states)
- Methodology, For reviewers, Admin, Settings
- nine engine and network error states

**Perspectives used:** creative director, product designer, visual designer, research development professional, first-time user, accessibility specialist, frontend engineer, QA.

**Checks**

| Check | Result |
|---|---|
| pytest | 304 passed, 5 skipped |
| `recorded-run.js` sha256 | unchanged |
| backend / config.js / .github diff | empty |
| CSP grep | 0 inline styles, 0 inline scripts, 0 external origins |
| Required wording | all present |
| axe | 0 violations, 23 states + 16 flow states |
| Page-level overflow | none at 320–1280 |
| Focus indicator | visible on every focusable element of 9 pages; all inputs labelled |
| Reduced motion | 0 transitions |
| Keyboard | home order correct; results row → Enter opens detail (focus on its title) → Esc returns focus to the row |
| Downloads (live) | .xlsx 200 (11 KB), .ics 200 (10 KB) |
| Simulated alert | "Alert recorded. No email was sent." with the dummy-mode note |
| Console | no script errors; only the browser's own logs of the expected 4xx/5xx |

**Anti-AI detector** (§07), looked for and judged:

- **Absent:** gradients, glow, glass, card shadows, nested cards, sparkle icons, emoji, placeholder art, entrance animations, all-caps eyebrows.
- **Present but justified:**
  - the funnel figures (real recorded counts, the brand device; not decorative metrics);
  - the 2×2 "What you can rely on" grid on Home (hairline, substantive claims, each backed on Methodology);
  - middot strings in the footer (required or owner wording).
- **Present and not justified:** see issues B-03 (two container systems) and B-09 (mixed disclosure markers).

### Baseline score

| # | Dimension | Weight | Score | Evidence |
|---|---|---|---|---|
| 1 | Visual craftsmanship | 12 | 7 | Home and Methodology are composed and quiet (`1440/home`, `1440/about`). App pages show clipping and alignment slips (B-01, B-03, B-07). |
| 2 | Brand distinctiveness | 8 | 8 | Funnel figures, Sora 400 display and the logo sign-off are recognisable (`1920/home`). App pages are calm but carry little brand. |
| 3 | Typography and hierarchy | 10 | 6.5 | h2 is drawn in 8 size/weight combinations (13/600, 15/600, 20/500, 22/500, 24/500, 28/400, 28–36/400, 28–40/400). Panel labels are 15 px against a 16 px spec. The status chip drops to 12 px (B-04, B-15). |
| 4 | Colour and surfaces | 8 | 8 | One action blue, coral only on evidence, red only in errors and alerts. A wall of blue underlined titles on Deadlines (B-08). |
| 5 | Layout, alignment, spacing | 10 | 6 | Logo and nav jump 120 px between Find funding and Results at 1440 (B-03). Uneven form-section spacing (B-07). Footer floats mid-screen on short pages (B-06). 8 breakpoints (B-14). |
| 6 | Information architecture | 8 | 8 | Clear main nav plus a per-search subnav. Recorded example labelled in the header chip and banner (`1440/results-recorded`). |
| 7 | Task efficiency and usability | 12 | 7 | All 7 flows complete on the harness. Evidence sits below the fold of the detail panel (B-05). Deadline hidden on tablets (B-01). Wrong next-step copy after a failed alert send (B-02). |
| 8 | Component consistency | 8 | 6.5 | Three disclosure markers (native ▶, chevron, ▶ text). Access-code card is the only boxed panel on the page. Link styles differ between Results and Deadlines titles (B-08, B-09, B-10). |
| 9 | Responsive design | 6 | 5 | Results table hides the sponsor deadline at 768 and 900, and clips it at 1280 with the panel open. The Deadlines table clips at 768 and 900 (`clip.js`; `768/results-recorded`, `900/results-recorded`). Phones are good (`390/results-detail`, `320/home`). |
| 10 | Accessibility | 8 | 7.5 | axe 0, focus visible everywhere, keyboard path correct. A 12 px text size. No-run page has no h1 (B-17). Wide data tables scroll without a cue (B-18). Screen reader: **Unverified**. |
| 11 | Edge-case handling | 6 | 8 | Each engine error says what happened and offers a next step; entries are kept (`flows/*/err-*`). Validation is inline plus a summary (`1440/match-validation`). The send-failure copy is wrong (B-02). |
| 12 | Trust and credibility | 4 | 8.5 | Fit and eligibility are kept separate, quotes carry provenance, the recorded example is unmistakable, no percentages. |
| | **Weighted total** | | **70.9** | Gates: **fail** (score < 90; seven dimensions < 8; responsive gate fails on clipped essential content) |

### Issues

Severity: P0 = functional, accessibility or trust blocker; P1 = significant usability or hierarchy problem; P2 = inconsistency or moderate weakness; P3 = polish.

| ID | Page | Issue | Sev | Evidence | Proposed fix | Status | Verification |
|---|---|---|---|---|---|---|---|
| B-01 | Results, Deadlines | Tables hide or clip essential columns. Results: sponsor deadline off-screen at 768, clipped at 900 and at 1280 with the panel open; Award clipped at 768. Deadlines clips at 768/900. No scroll cue. | P0 | `clip.js`: results 892>720 @768, 892>852 @900, 782>732 @1280; calendar 910>720 @768. `768/results-recorded`, `900/results-recorded` | Move the card layout up to ≤1023 for both tables. Give the Opportunity column room at 1100–1439 so nothing scrolls | Verified | `clip.js` after: results and deadlines clip at no width (only Methodology/Admin data tables at 320/390, B-18). `iteration-01/768/results-recorded`, `iteration-01/1280/results-detail`, `iteration-01/1024/calendar-recorded` |
| B-02 | Alert review | A failed send says "…then choose Find opportunities again. Your draft is still here." The search-page instruction leaks into Review and "still here" is repeated. | P1 | `flows/1440/live-review-send-fail` | `api()` gives a context-free network message; the search flow adds its own next step | Verified | `api()` network failure is context-free; the search flow adds its own next step. `iteration-02/flows/*/live-review-send-fail` reads "Alert not recorded: The SIGNAL server could not be reached. Check your connection and try again. Your draft is still here."; `err-network` keeps "choose Find opportunities again" |
| B-03 | All | Two container systems: Home, Find funding, Methodology at 1152 px (logo x=144 at 1440), Results/Deadlines/Review at 1392 (logo x=24). The header jumps on Find funding → Results. | P1 | `1440/match-researcher` vs `1440/results-recorded` | Put Find funding (an app page) on the wide shell. Marketing and document pages keep the narrower one, a deliberate "bold front / calm app" boundary | Verified | Find funding, Results, Deadlines and Review share the wide shell; logo at x=24 on all four at 1440 (`iteration-01/1440/match-researcher`) |
| B-04 | All | Heading roles drift: 8 h2 treatments; panel labels 15 px vs 16 px spec; form sections 20 px vs 24 px spec | P1 | CSS inventory; `1440/match-researcher`, `1440/review-recorded` | Three roles: display section (Sora 400 clamp 28–40), section (Sora 500 24), panel label (Inter 600 16) | Verified | Form sections 24/500, panel labels Inter 16/600, record title 20/500, home sections one clamp (`iteration-01/1440/match-researcher`, `review-recorded`) |
| B-05 | Results detail | Evidence, the product's core trust element, starts below the panel fold; the panel ends at the "Evidence" label at 1440×900 | P1 | `1440/results-detail` | Evidence-first order: title → indicators → evidence → why it matches → facts → calculation | Verified | Detail order: title, indicators, Why it matches, Evidence (with the calculation), Eligibility, facts, Next steps. Evidence starts inside the panel at 1440×900 (`iteration-02/flows/1440/live-detail`) |
| B-06 | Results (no run), short pages | Footer floats mid-viewport with empty canvas below | P1 | `1440/results-no-run` | Body is a min-height 100dvh column; main grows | Verified | `iteration-01/1440/results-no-run`: footer on the viewport bottom |
| B-07 | Find funding | "Constraints" has a trailing rule and 65 px under it; "Start from" has neither | P2 | `1440/match-researcher` | One form-section heading treatment | Verified | Legend floated into the section: same rule and spacing as "Start from" (`iteration-01/1440/match-researcher`) |
| B-08 | Deadlines | Every opportunity title is a blue, fully underlined link, a dense wall of underlines; the same titles are ink on Results | P2 | `1440/calendar-recorded` | Table-title links: ink text with a quiet underline that turns Trust Blue on hover/focus | Verified | Agenda titles are ink with a `--line-3` underline, Trust Blue on hover/focus (`iteration-02/768/calendar-recorded`; scratch check at 1024) |
| B-09 | Results, Find funding, banner | Disclosure markers: native triangle (calc), chevron (Advanced, Rated Excluded), "▶" (Recording details) | P2 | `1440/results-detail`, `1440/results-recorded` | One chevron marker for every `details` | Verified | Calc and the recorded-strip summary use the disclosure chevron (`iteration-01/1280/results-detail`). Technical page TOC still native: T-03 |
| B-10 | Find funding (403) | Access-code panel is the only bordered card; its "See the recorded example" link is indented 13 px off the grid | P2 | `flows/1440/err-403-access` | Hairline section; align the link | Verified | Hairline section with no box and no stacked double rule; "See the recorded example" on the grid (`iteration-02/flows/1440/err-403-access`) |
| B-14 | CSS | 8 breakpoints (400, 520, 620, 760, 860, 900, 960, 1099) | P2 | `app.css` | Consolidate 860/900 into 960 | Verified | 860/900/1099/400 retired: 520, 620, 760, 960, 1023, 1279; overflow none at 7 widths |
| B-15 | Header | Status chip text 12 px at ≤400 | P2 | `app.css:98` | 13 px | Verified | Rule removed; chip stays 13 px |
| B-16 | Results | Counters line breaks with an arrow at a line start and a dangling divider at 768–900 | P2 | `768/results-recorded` | Grid form up to 1023 | Verified | `iteration-01/768/results-recorded`: counters in an even grid, no orphan arrow |
| B-17 | Results (no run) | No h1; the empty state starts with an h2 | P2 | `1440/results-no-run` | Empty-state title becomes the page h1 | No change needed | Verified: The page already has a visually hidden h1 (`app.js` noRun); the visible title is its h2. axe 0 |
| B-18 | Methodology, Admin | Wide data tables scroll horizontally at 320/390 with no cue | P3 | `clip.js` (about 341>288 @320, admin 522>358 @390) | Edge shadow cue on scrollable tables (CSS only) | Verified | Done as a text cue, not a shadow (DESIGN.md §6 forbids gradients): "Scroll sideways to see the whole table." above a table only while it overflows, linked by `aria-describedby`. `b18.js`: hints exactly where `clip.js` reports overflow (About @320, Admin @320 and @390), none elsewhere at 320/390/768/1440. `iteration-04/390/admin` |
| B-19 | Results detail | "Medium Strong": fit word next to rubric tier can read as contradictory | P2 | `1440/results-detail` | Owner decided "Tier only in calculation": the fit word and bars everywhere; the rubric tier only inside "How this fit was calculated" | Verified | Owner decision applied: `fitLabel` shows the word only; "Rubric tier: Strong, shown as Medium" is the first row of the calculation (`iteration-03/1440/results-detail`, home specimen at 1440/390) |
| B-20 | Results 390 | "Edit search" sits above the subnav tabs | P3 | `flows/390/live-results` | Place it after the tabs | Verified | "Edit search" on its own row below the tabs (`iteration-02/flows/390/live-results`) |
| B-21 | Recorded banner 768–900 | "Recording details" and "Leave the example" wrap onto odd lines | P3 | `768/results-recorded` | Let the banner wrap as two clean rows | Verified | At ≤1279 the sentence takes the first row; "Recording details" and "Leave the example" share the second (`iteration-03/900/results-recorded`, `390/results-recorded`) |
| B-22 | Alert review | "Simulated sending" tag sits high against the h1 baseline | P3 | `1440/review-recorded` | Align to baseline | Verified | Tag raised to the cap height, no tracking (`iteration-02/1440/review-recorded`) |
| I1-01 | Deadlines 1024–1279 | "Next action" column squeezed to six lines while titles get the width | P2 | `iteration-01/1024/calendar-recorded` | Minimum width on the next-action column | Verified | Next action min-width 200 px at ≥1024: three lines instead of six (scratch check at 1024; `iteration-02/1440/calendar-recorded`) |
| T-01 | For reviewers | Contents list numbers entries twice and clips two-digit markers ("0. 10.", ".1. 11.") | P2 | `baseline/1440/technical` (top) | No list marker (entries carry numbers); Methodology index style | Verified | Contents list has no second marker; entries in the Methodology index style with a hairline rail (`iteration-03/1440/technical`) |
| T-02 | For reviewers | ASCII data-flow diagram striped line by line (inline-code background inside `pre`) | P2 | `baseline/1440/technical` (top) | `pre code` without background | Verified | `pre code` has no background; the diagram reads as one block (`iteration-03/1440/technical`) |
| T-03 | For reviewers | Contents uses the native triangle, weight 700; h3 18 px; stacked-table labels 12 px in bordered cards at ≤600 | P2 | `technical.css` | Shared chevron, 600 weight, 16 px h3, 13 px labels, hairline rows | Verified | Shared chevron, weight 600, h3 16 px, stacked rows as hairlines with 13 px `--text-2` labels at ≤960 (`iteration-03/320/technical`) |

| I2-01 | Results | The summary line "7 opportunities rated from 15 checked." repeats the counters directly below it | P3 | `iteration-02/1440/results-recorded` | Drop the sentence or fold it into the counters | Verified | The lead is hidden unless it adds something (hidden results or an empty search); the counters carry the numbers (`iteration-03/1440/results-recorded`) |

### Next iteration priorities
Iteration 1 (foundation):
- B-01: card breakpoint and table room
- B-03: shell
- B-04 and B-15: type roles
- B-06: footer
- B-07: form sections
- B-09: disclosure marker
- B-14: breakpoints
- B-16: counters

---

## Iteration 1: Foundation (2026-12-06)

**Scope:** shell and containers, type roles, breakpoints, table reflow, footer placement, disclosure markers.
**Starting score:** 70.9. **Ending score:** 76.2.
**Perspectives:** visual designer, frontend engineer, accessibility specialist, research development professional (tablet use).
**Screenshots inspected:** `iteration-01/` all 23 states × 9 widths; flows at 1440/390; compared against `baseline/`. Notably 768/900/1024/1280 Results and Deadlines, 1440 Find funding, 1440 no-run.

**Implemented** (`public/signal/app.css`, `match.html`, one line in `app.js`):
- **Tables reflow before they clip.**
  - Results and Deadlines switch to their stacked layout at ≤1023 instead of ≤760. Results cards use an auto-fill grid, so a tablet shows four facts per row.
  - The detail column appears from 1280, at `clamp(380px, 30vw, 480px)`; below that the detail opens as the full view. `app.js` `WIDE()` follows the same 1280 breakpoint. No IDs changed.
- **One shell for the app.** Find funding moved to the wide container that Results, Deadlines and Review use. Its form is capped at 800 px with the rail on the right edge. Home, Methodology, For reviewers and Admin keep the narrower document container. This is the deliberate "bold front, calm app" boundary.
- **Type roles:**

  | Role | Spec |
  |---|---|
  | Form section | Sora 500 24 (was 20) |
  | Panel labels (rail, access, side lists) | Inter 600 16 (was 15) |
  | Record title in the detail | Sora 500 20 (was 22) |
  | "What you can rely on" | uses the home section clamp |

  Every 12 px text size is gone from `app.css`.
- **Footer** sits on the viewport bottom: body is a min-height column and main grows.
- **Fieldset legends** are floated into their section, so "Constraints" matches "Start from".
- **One chevron** for every disclosure in `app.css`.
- **Breakpoints:** 860, 900, 1099 and 400 retired. The set is now 520, 620, 760, 960, 1023, 1279.

**Tests:** pytest 304 passed, 5 skipped. recorded-run sha256 unchanged. Guard diff empty. CSP clean. Required wording present. axe 0 (23 states + 16 flow states). Overflow none at 7 widths. `clip.js` clean for Results and Deadlines. `focus.js` 0 issues on 9 pages. Keyboard path unchanged (row → detail → Esc returns focus). Flows: 32 states, no errors; .xlsx/.ics 200.
**Regressions discovered:** none in the rendered pages.

**Process slip, reverted.** During the first capture run, iteration 2 edits to `app.js` were made while the harness was serving pages. The run was stopped and its shots deleted. `app.js` was restored to the iteration 1 state and the capture rerun from scratch. No contaminated evidence is kept.
**Changes reverted:** none.

**Remaining weaknesses:**
- Evidence below the panel fold (B-05).
- Send-failure copy (B-02).
- Access card (B-10).
- Deadlines link wall (B-08) and squeezed next-action column (I1-01).
- Technical page outside the system (T-01 to T-03).
- No scroll cue on wide data tables (B-18).

**Next iteration priorities (usability):** B-02, B-05, B-08, B-10, B-20, B-22, I1-01.

| # | Dimension | Base | It. 1 | Evidence |
|---|---|---|---|---|
| 1 | Visual craftsmanship | 7 | 7.5 | Aligned shell; nothing clipped |
| 2 | Brand distinctiveness | 8 | 8 | Unchanged |
| 3 | Typography | 6.5 | 7.5 | Roles consolidated in `app.css`; For reviewers still off-system (T-03) |
| 4 | Colour | 8 | 8 | Unchanged |
| 5 | Layout and spacing | 6 | 7.5 | Shell, legends, footer, breakpoints |
| 6 | Information architecture | 8 | 8 | Unchanged |
| 7 | Task efficiency | 7 | 7.5 | Deadline visible at every width; evidence still below the fold |
| 8 | Component consistency | 6.5 | 7 | Disclosures unified in the app; access card, link styles, technical TOC remain |
| 9 | Responsive | 5 | 7 | Clipping gone; next-action column squeezed at 1024; no scroll cue at 320 |
| 10 | Accessibility | 7.5 | 7.5 | Same checks pass; 12 px labels remain on For reviewers |
| 11 | Edge cases | 8 | 8 | Unchanged |
| 12 | Trust | 8.5 | 8.5 | Unchanged |
| | **Weighted** | **70.9** | **76.2** | Gates: fail (below 90; dimensions under 8) |

---

## Iteration 2: Usability (2026-12-06)

**Scope:** the detail panel's reading order, recovery copy, the access step, link density on Deadlines, phone navigation order.
**Starting score:** 76.2. **Ending score:** 77.8.
**Perspectives:** research development professional (scanning deadlines), faculty researcher (checking a rating), accessibility specialist, frontend engineer.
**Screenshots inspected:** `iteration-02/` at 1440/768/390, all flows at 1440/390, plus a scratch check at 1440/1024 (deleted after inspection) for the detail, Deadlines and Review.

**Implemented** (`public/signal/app.js`, `public/signal/app.css`; no IDs changed):
- **Evidence first (B-05).** The detail now reads: title, indicators, Why it matches, Evidence with "How this fit was calculated", Eligibility, facts, Next steps. At 1440×900 the first quote is inside the panel without scrolling.
- **Recovery copy (B-02).** A network failure in `api()` now says only what happened and what to do; the search page adds "choose Find opportunities again" itself, so Review no longer inherits it.
- **Access step (B-10).** The only bordered card in the app is now a hairline section; quiet buttons lose side padding so the recorded-example link sits on the grid. A stacked double rule found during this iteration was removed before commit.
- **Deadlines (B-08, I1-01).** Titles are ink with a quiet underline, Trust Blue on hover and focus. The next-action column keeps 200 px at ≥1024.
- **Phones (B-20).** "Edit search" moves below the subnav tabs.
- **Review (B-22).** The "Simulated sending" tag aligns with the title.

**Tests:** pytest 304 passed, 5 skipped. recorded-run sha256 unchanged. Guard diff empty. CSP clean. Required wording counts unchanged. axe 0 (23 capture states + 16 flow states). Overflow none at 7 widths. `focus.js` 0 issues on 9 pages. Keyboard path unchanged (row, detail, Esc returns focus). Flows: 32 states, no errors; .xlsx and .ics 200. Console errors are the expected 4xx/5xx network logs on error flows only.
**Regressions discovered:** the access section's double rule (fixed in this iteration).
**Changes reverted:** none.

**Remaining weaknesses:**
- For reviewers page outside the system (T-01 to T-03).
- Recorded banner wrapping at 768–900 (B-21).
- Repeated summary line on Results (I2-01).
- No scroll cue on wide data tables at 320/390 (B-18).
- Fit word beside the rubric tier (B-19, owner).

**Next iteration priorities (craft and cross-page consistency):** T-01, T-02, T-03, B-21, I2-01.

| # | Dimension | It. 1 | It. 2 | Evidence |
|---|---|---|---|---|
| 1 | Visual craftsmanship | 7.5 | 7.5 | Cleaner access step and Deadlines; For reviewers unchanged |
| 2 | Brand distinctiveness | 8 | 8 | Unchanged |
| 3 | Typography | 7.5 | 7.5 | Unchanged |
| 4 | Colour | 8 | 8 | Blue now only on actions in the agenda |
| 5 | Layout and spacing | 7.5 | 7.5 | Unchanged |
| 6 | Information architecture | 8 | 8 | Unchanged |
| 7 | Task efficiency | 7.5 | 8 | Evidence in view on opening a result; next action readable at 1024 |
| 8 | Component consistency | 7 | 7.5 | No bordered card left in the app; technical TOC remains |
| 9 | Responsive | 7 | 7.5 | Phone nav order; next-action column; scroll cue still missing |
| 10 | Accessibility | 7.5 | 7.5 | Same checks pass; 12 px labels remain on For reviewers |
| 11 | Edge cases | 8 | 8.5 | Recovery copy fits its page |
| 12 | Trust | 8.5 | 8.5 | Unchanged |
| | **Weighted** | **76.2** | **77.8** | Gates: fail (below 90; dimensions under 8) |

---

## Iteration 3: Craft and cross-page consistency (2026-12-06)

**Scope:** the For reviewers page brought into the shared system, the recorded banner, the Results lead line, the B-19 owner decision, small type consistency.
**Starting score:** 77.8. **Ending score:** 79.9.
**Perspectives:** visual designer, IT reviewer (For reviewers), faculty researcher (reading a rating), accessibility specialist.
**Screenshots inspected:** `iteration-03/` at 1440, 1024, 900, 768, 390, 320 (1440/768/390 committed), flows at 1440/390, plus scratch checks (deleted after inspection).

**Implemented:**
- **For reviewers (T-01 to T-03)** in `technical.css`:
  - contents list without a double marker, in the Methodology index style;
  - the shared chevron;
  - h3 16 px;
  - stacked tables as hairline rows with 13 px labels;
  - its breakpoint aligned to 960;
  - `pre code` loses the inline-code background, so the diagram is one block;
  - the "Prompt and rubric are public" note gets space before section 1.
- **Recorded banner (B-21):** below 1280 the sentence takes the first row and the two actions share the second.
- **Results lead (I2-01):** no longer repeats the counters. It appears only for hidden results or an empty search (`#count` kept, `hidden` when empty).
- **B-19 (owner decision, "Tier only in calculation"):** the fit word and bars only, everywhere. "Rubric tier: Strong, shown as Medium" opens "How this fit was calculated", using the Methodology table's own terms. No rubric, API or ID change. `DESIGN.md` §7 and `BRAND_KIT.md` §6 updated.
- The rule sentence inside the calculation is 14 px, like the rest of the block.

**Regression found and fixed:**
- Iteration 2's 200 px minimum on the Deadlines "Next action" column made the table 47 px too wide at 1024 (`clip.js`: 1023>976).
- It was missed because iteration 2 did not run `clip.js`. The minimum is now 150 px at 1024–1279 and 200 px from 1280.
- `clip.js` is now part of every iteration's checks.

**Process note:** the first iteration 3 capture was stopped and deleted when B-19 arrived, so that no evidence predates the final state.

**Tests:**
- pytest 304 passed, 5 skipped.
- recorded-run sha256 unchanged, guard diff empty, CSP clean, wording counts unchanged.
- axe 0 (23 capture states + the 16 flow states at 1440; flows also run at 390 without axe).
- Overflow none at 7 widths.
- `clip.js` clean except B-18 (Methodology/Admin data tables at 320/390).
- `focus.js` 0 issues; keyboard path unchanged.
- Flows 32 states, no errors; .xlsx and .ics 200.
- No reading text below 13 px. The only smaller sizes are glyphs inside 16–18 px status icons whose word sits beside them.

**Changes reverted:** none.

**Remaining weaknesses:** B-18 scroll cue; Find funding is still one long technical form (next: the guided search brief); layout at 1440 leaves a wide gap between form and rail.

| # | Dimension | It. 2 | It. 3 | Evidence |
|---|---|---|---|---|
| 1 | Visual craftsmanship | 7.5 | 8 | For reviewers clean; banner rows; nothing off-grid in the inspected states |
| 2 | Brand distinctiveness | 8 | 8 | Unchanged |
| 3 | Typography | 7.5 | 8 | One system across all 9 pages; no 12 px reading text |
| 4 | Colour | 8 | 8 | Unchanged |
| 5 | Layout and spacing | 7.5 | 7.5 | Find funding gap at 1440 remains |
| 6 | Information architecture | 8 | 8 | Unchanged |
| 7 | Task efficiency | 8 | 8 | Unchanged |
| 8 | Component consistency | 7.5 | 8 | Disclosures, contents and stacked tables share one pattern |
| 9 | Responsive | 7.5 | 7.5 | 1024 regression fixed; B-18 open |
| 10 | Accessibility | 7.5 | 8 | 12 px labels gone; axe 0 everywhere tested |
| 11 | Edge cases | 8.5 | 8.5 | Unchanged |
| 12 | Trust | 8.5 | 9 | Fit reads as one word; the tier is shown where it is explained |
| | **Weighted** | **77.8** | **79.9** | Gates: fail (below 90; layout and responsive 7.5) |

---

## Guided search: implementation (2026-12-06)

**Scope:** the owner brief "Guided Funding Search Experience". Find funding becomes a four-step guided form (Search type, Research details, Search criteria, Review) with a split screen, a step list, a sticky Back / Continue bar and an honest processing state. Owner answers: coral stays evidence-only, Porcelain = `--canvas`, the draft is kept for this tab only, sequencing after iteration 3.
**Starting score:** 79.9. **Ending score:** 81.7.
**Screenshots:** `guided-before/` (the old form, 1440/1024/768/390) and `guided-after/` (12 states × 1440/1024/768/390/320, flows at 1440/390; 1440 and 390 committed).
**Documentation:** `docs/redesign/GUIDED-SEARCH.md` (flow, field-to-API map, edge matrix, accessibility, files, limitations); `DESIGN.md` §8a.

**Implemented:**
- `match.html` rewritten as the guided shell. Field IDs kept except two: the career stage `<select id="stage">` and the deadline window `<select id="horizon">` became radio groups named `stage` and `horizon`, read by name in `app.js` (`pick()`). Three non-field IDs went with the old layout: `runactions`, `src-label` and `sys-status` (the status chip; its code checks the element exists). No other page or the backend referred to any of them. The request body, access-code flow, errors and duplicate-submit guard are the existing code.
- Step controller in `app.js`: validation on Continue with the engine's own limits, focus to the question after each step, URL hash per step with browser Back, a deep link honoured only when earlier steps are complete, the draft in `sessionStorage["signal.draft"]`, review groups with Edit, a run hook that hides the steps while searching.
- Career stage defaults to "Not stated" (sent literally, never inferred). Unsupported brief fields (institution, methods, minimum award, sources picker) are not shown.
- Guided-shell CSS: tokens only, no coral, no new colours.
- Capture and flow tools walk the steps; full-page shots lay the sticky bar out in flow.

**Found and fixed during verification:**
- Focus fell to the page body after a failed search (the button it came from hides while running). Now: the "Searching for funding" heading while running, the error message after.
- At 390 the sticky bar partly covered the focused rules field and a review Edit button. `scroll-padding-bottom` on the page and `scroll-margin-bottom` on every focusable in a step fixed it.
- Advanced criteria lost the space between its two fields; recorded-example mode showed "Your entries are kept in this browser tab"; the privacy rule stopped short of the column.

**Tests:**
- Request body per mode (intercepted): exact `input_type`, `input_text`, `profile`, `options`; nothing from other modes.
- One real harness run per mode completed with one POST each despite a double click.
- Edge script: all its checks pass. `edge.js` covers 10 of the 20 rows in GUIDED-SEARCH.md §3; the other rows were verified by flows, payload tests and screenshots (corrected 6 Dec 2026; this line said "14 cases").
- Keyboard-only through all four steps at 1440 / 390 / 320: every stop visible and unobscured; failure lands on the message.
- Flows: all engine messages verbatim (403 shows the access panel, 429, 503 ×4, network).
- axe 0 on the 12 guided states; no overflow at 5 widths.
- pytest 304 passed, 5 skipped; recorded-run sha unchanged; guard diff empty; CSP clean; wording counts unchanged (disclaimer 8).

**Open for the passes:** the reason Find funding is disabled ("Enter an access code first.") sits far from the button; the header wraps to two rows at 390; the guidance column is empty below the lead on long steps.

| # | Dimension | It. 3 | Guided | Evidence |
|---|---|---|---|---|
| 1 | Visual craftsmanship | 8 | 8 | Clean shell; small spacing faults fixed |
| 2 | Brand distinctiveness | 8 | 8 | Unchanged |
| 3 | Typography | 8 | 8 | Sora question, Inter controls |
| 4 | Colour | 8 | 8 | Tokens only, coral untouched |
| 5 | Layout and spacing | 7.5 | 8 | The 1440 form/rail gap is gone; 34/66 split |
| 6 | Information architecture | 8 | 8.5 | One decision per step; review before search |
| 7 | Task efficiency | 8 | 8.5 | Example fills in one click; defaults carry step 3 |
| 8 | Component consistency | 8 | 8 | Option rows, hairline review |
| 9 | Responsive | 7.5 | 7.5 | Guided form fine at 320–1440; B-18 still open |
| 10 | Accessibility | 8 | 8 | Keyboard and focus verified; one focus loss fixed |
| 11 | Edge cases | 8.5 | 9 | Draft, deep link, mode switch, every engine error |
| 12 | Trust | 9 | 9 | Unsupported fields omitted; honest processing |
| | **Weighted** | **79.9** | **81.7** | Gates: fail (below 90; responsive 7.5) |

---

## Guided search G1: Visual balance (2026-12-06)

**Starting score:** 81.7. **Ending score:** 82.3. **Screenshots:** `guided-g1/` (5 states, 1440 and 1024).

**Implemented:**
- **One top line.** On desktop every step's first control starts on the question's top line (`--gq-top`: the guide's top padding + the step list + its spacing). Measured: question 228 / first control 228 at 1280–1920, 220 / 220 at 1024. Step 1 is no longer vertically centred, so content no longer jumps between steps; the review list's ink rule sits on the same line.
- The "a message is showing" spacing rule had matched always (the status container is never `hidden`, only its children); now scoped with `:has`.
- Step 3 states the coverage itself, so the guidance column's copy of it is hidden on that step.
- Review: the privacy notice and the run notes read as one block (16 px apart, not 32).

**Checked, unchanged:** question line breaks (3 lines at 1440, 2 at 1024), option row dimensions (≥88 px, icon/text/radio columns aligned across rows), bar buttons at the content edges.

| Dimension | Before | After | Evidence |
|---|---|---|---|
| Visual craftsmanship | 8 | 8.5 | Shared top line; no jump between steps; review notes grouped |
| | **81.7** | **82.3** | Gates: fail (responsive 7.5) |

---

## Guided search G2: Form usability (2026-12-06)

**Starting score:** 82.3. **Ending score:** 82.7. **Screenshots:** `guided-g2/` (Review with an access code required, 1440 and 390).

**Decisions (no change):**
- **Topics mode keeps four steps.** Merging criteria into review for one mode would change the step count by mode; the deadline window applies to topics as much as to the others.
- **Required count:** researcher 2 (name, areas), project 1, topics 1. Optional fields say "(optional)"; required ones are unmarked because most fields are required.
- **Defaults:** deadline window 3 months, internal deadline 14 days (the engine's), career stage "Not stated" (never inferred), show all ratings.
- **Order:** the example button comes first on Research details, so a first-time visitor sees what a good entry looks like before typing.

**Implemented:**
- **The reason Find funding is disabled sits beside it.** "Enter an access code first." was written below the run notes, about 200 px from the button. It is now in the action bar next to Find funding and describes the button (`aria-describedby="runneed"`); hidden on other steps.
- Below 520 px a bar message takes its own row above the buttons instead of wrapping to three lines between them.
- Continue and Find funding keep the right edge when no message shows.

**Tests:** bar geometry with and without an access code at 1440 and 390 (`g2.js`): Back left, primary right, the reason between them (1440) or above them (390).

| Dimension | Before | After | Evidence |
|---|---|---|---|
| Accessibility | 8 | 8.5 | The disabled state is explained where it is and announced with the button |
| | **82.3** | **82.7** | Gates: fail (responsive 7.5) |

---

## Guided search G3: Interaction (2026-12-06)

**Starting score:** 82.7. **Ending score:** 83.3. **Screenshots:** `guided-g3/option-states-1440.png` (selected + keyboard focus, hover).

**Implemented:**
- **Return to review.** After Edit on Review (or a completed step in the step list while on Review), the primary reads "Return to review" and goes straight back once the changed step is valid, instead of walking through the steps in between. If the change needs more input first (a new search type with an empty description), the flow stops at that step.
- The radio inside a focused option row no longer draws a second focus box; the row's ring is the one indicator.

**Checked, unchanged:** hover (canvas surface, darker border), selected (tint, brand border, brand icon, filled radio), error (word + icon under the field, count in the bar), advanced indicator ("1 changed from the defaults", ink 500), Back (values intact), processing (heading "Searching for funding", elapsed time, Stop waiting, no stages), recovery (engine message above Review, entries intact, focus on the message).

**Tests:** `g3.js` (edit details → Return to review → review shows the new name; edit type → switch to project → details first, then review; step-list edit → criteria → review); keyboard pass 1440/390/320 clean.

| Dimension | Before | After | Evidence |
|---|---|---|---|
| Task efficiency | 8.5 | 9 | One click back to Review after an edit |
| | **82.7** | **83.3** | Gates: fail (responsive 7.5) |

---

## Guided search G4: Responsive and accessibility (2026-12-06)

**Starting score:** 83.3. **Ending score:** 83.7. **Screenshots:** `guided-g4/` (12 states × 1440/1024/768/390/320, 1440 and 390 committed; flows 1440/390).

**Implemented:**
- **Header on one row on phones.** The guided header (logo, Methodology, Leave search) no longer wraps under 760 px; under 520 px Methodology hides (it stays in the footer, and after a search the done panel links to the results). Header 65 px at every width, from 87 at 390.

**Verified:**
- Short viewports (390×420 and 320×400 as an on-screen keyboard stand-in) and 200% zoom (640×450): name, areas and rules focused one by one, and the first error after Continue, all clear of the sticky bar; no overflow.
- Keyboard-only through all four steps at 1440 / 390 / 320: every stop visible and unobscured.
- axe 0 on the 12 guided states; flows 32 states with no errors or overflow; no overflow in 60 shots.
- pytest 304 passed, 5 skipped; recorded-run sha unchanged; guard diff empty; CSP clean; wording counts unchanged.

**Not done:** a real screen-reader pass (VoiceOver/NVDA). Semantics checked in markup and axe only.

| Dimension | Before | After | Evidence |
|---|---|---|---|
| Accessibility | 8.5 | 9 | Keyboard, short viewport, zoom and focus all verified; axe 0 |
| Responsive | 7.5 | 7.5 | The guided form holds 320–1920; B-18 (wide tables at 320/390) is still open, so not raised |
| | **83.3** | **83.7** | Gates: fail (below 90; responsive 7.5). Guided passes stop here; B-18 and the rest go to iteration 4 |

---

## Iteration 4: Responsive and accessibility (2026-12-06)

**Scope:** B-18, touch targets at phone widths, contrast, edge states.
**Starting score:** 83.7. **Ending score:** 84.7.
**Screenshots:** `iteration-04/` at all nine widths (243 shots; 1440/768/390 committed) and flows at 1440/390.

**Implemented:**
- **B-18 scroll cue.** `scrollHints()` in `app.js` puts "Scroll sideways to see the whole table." above any data table that actually overflows, and ties it to the table region with `aria-describedby`. A ResizeObserver on the page re-checks when the layout changes, so tables drawn later are covered too. **Deviation:** the planned cue was a CSS edge shadow; it is words instead, because `DESIGN.md` §6 rules out gradients, and words are clearer.
- **Touch targets at ≤760 px** (desktop unchanged):
  - 44 px for footer links (full and compact), the recorded-strip controls, Leave search, Edit search, the header logo link, the Methodology index, the contents links on For reviewers, the home text links, the results toolbar, small buttons (Print, Copy) and inputs, selects and buttons generally;
  - result titles 44 px;
  - the review checkbox 24 px, inside its full-width label.
- **Contrast** (computed):
  - Disabled button text moves from `--text-3` on `--sunk` (4.38:1) to `--text-2` (5.72:1). WCAG exempts disabled controls, but Find funding's disabled label sits beside the reason it is disabled.
  - Guided option rows now use `--border-control` (3.21:1) instead of `--line-2` (1.61:1), per `DESIGN.md` §3 for control boundaries.
  - Checked and passing: `--text-2` 6.31 / 5.99, `--text-3` 4.84 / 4.59 (surface / canvas), brand on tint 7.90, footer text 8.78, footer links 5.90, error 7.36.

**Regression found and fixed in the iteration:** the first footer-spacing rule (`.site-footer ul{gap:0}`) also removed the compact footer's column gap at 390 ("MethodologyPrivacy and data…"). It is now scoped to `.sf-nav`, and the compact row gap alone is zeroed. Seen in the recapture of `390/results-no-run`.

**Edge states inspected (390 and 1440):** no run, filter-empty, the alert review, results with the counters stacked, the guided error state and all engine error flows. No issues; the "Rated Excluded" counter label is existing product wording and is left alone.

**Tests:**
- Touch audit (`touch.js`, 390 and 320, 9 page states): nothing under 24 px; nothing under 44 px except the 24 px checkbox inside its label.
- pytest 304 passed, 5 skipped; recorded-run sha unchanged; guard diff empty; CSP clean; wording counts unchanged.
- axe 0 on 27 states; flows 32 with no errors or overflow; 243 shots, no overflow.
- `clip.js`: only the three hinted tables. `focus.js` 0 issues on 9 pages; keyboard pass through the guided form clean at 1440/390/320.

| # | Dimension | Before | After | Evidence |
|---|---|---|---|---|
| 4 | Colour | 8 | 8.5 | Control boundaries 3:1 everywhere; readable disabled text |
| 9 | Responsive | 7.5 | 8.5 | B-18 closed; 44 px targets on phones; footers fit |
| | **Weighted** | **83.7** | **84.7** | Gates: fail (below 90). Every dimension now ≥ 8 |

---

## Iteration 5: Independent critique (2026-12-06)

**Scope:** a fresh reviewer agent scored the `iteration-04/` screenshots against the `DESIGN-LOOP.md` rubric without seeing my scores, then the material findings were fixed.
**Independent score of iteration 4: 70.5**, against my own 84.7. The 14-point gap is a calibration problem in my scoring, recorded here as it stands. From this iteration on, the gate decision uses the lower, independent scale.
**Screenshots:** `iteration-05/` at all nine widths (243 shots; 1440/768/390 committed) and flows at 1440/390.

**Independent scores (iteration 4):** visual 7, brand 7, type 7.5, colour 7.5, layout 7, IA 7, task 6.5, components 6.5, responsive 6.5, accessibility 7, edge states 7.5, trust 8.5.

| ID | Pri | Finding (reviewer) | Decision | Status |
|---|---|---|---|---|
| C-01 | P1 | Bad recipient on Alert review: only a red border; the reason is grey text by the button | Error line with an icon under the field, tied to it with `aria-describedby`; shown after the field is left, not on every keystroke | Verified (flow `live-review-bad-recipient`) |
| C-02 | P1 | 403: "Access code needed" first appears ~1,080 px down | When a code is needed, the access panel moves to the top of Review (CSS `order`, not DOM order, so reading order matches only when needed; the panel already takes focus) | Verified (flow `err-403-access`) |
| C-03 | P1 | Error and success boxes have colour and a title but no icon | Every `.status.err`, `.alert.error`, `.status.ok`, `.alert.success` gets an 18 px "!" or check mark in a circle, the same mark as field errors | Verified (`match-error-502`, `err-*`, `live-review-*`, `live-done`) |
| C-04 | P1 | No type chosen: the message is only in the bar, 260 px below the options | Inline error with icon above the options, linked to the fieldset; the bar keeps its message | Verified (`match-type-error`) |
| C-05 | P1 | Results at 390: ~1.7 screens before the first result | Below 620 px the funnel wraps as one line, and the four filters and the sort sit behind "Filter and sort" (shows "(N on)"); search stays visible | Verified: first result at y≈1,150 (was ≈1,490); toggle tested (`aria-expanded`, count) |
| C-06 | P2 | Results nav: two active "Results"; "See the input used" in its own band; on 390 Review the list follows the confirm button | **Deferred.** The top nav marks the area and the sub-tab the page; merging them is an IA change beyond a refinement pass. Reordering Review on phones would make visual order differ from reading order | Open |
| C-07 | P2 | Recorded input is a boxed card; at 390 values wrap to 7 lines | Rebuilt with the Review hairline groups (`.rv`, `.rv-dl`); label stacks over value on phones | Verified (`match-recorded-input`) |
| C-08 | P2 | Small buttons ~32 px beside 48 px | Two sizes: 40 px compact on desktop (toolbar fields too), 44 px on phones (iteration 4) | Verified |
| C-09 | P2 | After recording, the confirm button stays primary and enabled | Button disabled after a recording until the draft or recipient changes, with the reason beside it; focus already moves to the message | Verified (flow `live-review-sent`) |
| C-10 | P2 | ~230 px empty band above the first field at 1440 | **Deferred to iteration 6** (a G1 decision of mine, not the owner's; worth revisiting) | Open |
| C-11 | P2 | Technical page: captions flush and one word a line at 390; diagram clipped without a cue | Captions 13 px `--text-2` with spacing, block in stacked tables; code blocks get the same "Scroll sideways" hint as tables | Verified |
| C-12 | P3 | "Rated Excluded"; raw word stem in a shortlist reason; full underlines on Deadline titles; "Update before grading." on a public page | "Rated Excluded" and the word stem come from the engine, left alone. Underlines go to iteration 6. The grading note is the owner's text: **flagged for the owner**, not edited | Partly open |

**Found while verifying (fixed):** the first version of C-01 inserted the error line when the email field lost focus. Clicking the checkbox straight after typing moved it down mid-click, so the click missed (the flow failed with "Clicking the checkbox did not change its state"). The error now waits for the click to finish.

**Tests:**
- pytest 304 passed, 5 skipped; recorded-run sha unchanged; guard diff empty; CSP clean; wording counts unchanged (disclaimer 8).
- axe 0 on 27 states and the 16 flow states at 1440; 32 flows, 0 errors; 243 shots, 0 errors; no overflow.
- `focus.js` 0 issues; keyboard pass through the guided form clean (error focus on `#runerror`); touch audit: nothing under 44 px except the 24 px checkbox inside its label; `clip.js` lists only the three hinted tables.

| # | Dimension | Independent (it. 4) | Estimated after fixes | Evidence |
|---|---|---|---|---|
| 4 | Colour | 7.5 | 8 | Status colour always has an icon and a word |
| 7 | Task | 6.5 | 7.5 | C-01, C-02, C-04, C-09: errors explained where they happen; no double recording |
| 8 | Components | 6.5 | 7.5 | C-03, C-07, C-08: one alert pattern, one group pattern, two button sizes |
| 9 | Responsive | 6.5 | 7.5 | C-05: results reachable on a phone |
| 10 | Accessibility | 7 | 7.5 | Errors linked to their fields and fieldset |
| 11 | Edge states | 7.5 | 8 | 403 and recipient errors visible in place |
| | **Weighted** | **70.5** | **74.2** | Estimate on the independent scale; not re-reviewed. My own scale: 85.7 (components 8.5, task 9.5). Gates: fail |

---

## Iteration 6: First viewport of the guided form (2026-12-06)

**Scope:** the open findings from iteration 5 that a refinement pass can settle.
**Screenshots:** `iteration-06/` (guided steps at 1440 and 1024); the full set is the final capture.

- **C-10, fixed.** The form panel no longer drops its first field to the question's line (about 230 px of empty space at 1440). It now starts level with the step list (`--gq-top: var(--g-pad)`). At 1440 the researcher step shows the name, research areas and career stage in the first screen, where before it showed the name and research areas. This reverses my G1 alignment choice: the reviewer was right that the alignment cost the first screen more than it gave.
- **Deadline title underlines (C-12), kept.** They are links to sponsor pages, in ink like the text around them; the faint underline is the only thing marking them as links. Results titles differ because they are buttons that open the detail panel, marked by the row.
- **C-06, still deferred.** Merging the top nav and the Results sub-tabs is an information-architecture change, and reordering Alert review on phones would separate visual order from reading order. Logged for a future redesign, not this loop.

**Tests:** keyboard pass through the guided form clean at 1440/390/320; no overflow; axe 0 on the captured steps.

| # | Dimension | Before (independent scale) | After | Evidence |
|---|---|---|---|---|
| 5 | Layout | 7 | 7.5 | First field in the first screen at 1440 |
| 1 | Visual | 7 | 7 | Unchanged judgment |
| | **Weighted** | **74.2** | **74.7** | Estimate; gates fail |

---

## Iteration 7: Results, cramped and confusing (owner request, 2026-12-06)

**Trigger:** the owner said Results felt "cramped, confusing and non intuitive" and asked for a review against the references (Ramp, Linear, Attio, Elicit), with a screenshot of the live page at about 1280 px. Owner decisions: **side panel on click** (Attio) and **funnel plus one toolbar** (Linear/Attio).
**Screenshots:** `iteration-07/` (Results, Deadlines and Alert review states at 1440/1280/1024/768/390) and flows at 1440/390.

**Diagnosis:**
- Two active "Results" tabs (C-06).
- Six layers before the first row.
- The detail panel opening on its own and squeezing the table to about 65%, so titles wrapped to three lines.
- An Eligibility column repeating "Needs verification" on every row under a note that already says it.
- Side counts mixed into the funnel.

**Implemented:**
- **One nav level (C-06 closed).** The per-search sub-tab is now "Opportunities" on Results, Deadlines and Alert review; "Results" names the area only. Less space between the sub-tabs and the h1.
- **The funnel tells one story.** Only the four narrowing steps (read → in window → checked → rated). Excluded, not checked (limit) and could not be read moved into "About these results" as sentences, zeros stated.
- **One note.** When every result needs verification, that note replaces the caveat line and carries the "About these results" link; the general "screening results, not decisions" sentence moved inside the disclosure.
- **One toolbar row.** Search, a Filter button ("Filter and sort" on phones, "(N on)" when filters are set), the count and Sort. The four filter selects open in a row below. Same IDs throughout.
- **Table full width.** Nothing opens on its own. Choosing a row opens the panel, and the table then keeps Opportunity, Fit and Sponsor deadline. Esc and Close bring back the full table, with focus on the row.
- **Fewer, truer columns.** The sponsor moved under the title ("National Institutes of Health, PAR-25-079"), as on Deadlines. Eligibility is a column only when it differs between rows.
- **Not needed:** the plan's smaller detail title. It was already Sora 500 at 20 px; it only looked large beside a narrow table.

**Measured (recorded run, 1440×900 and 1280×900):** with the panel closed no title wraps past two lines (was three); with the panel open at 1280 one long title takes three. At 1440, five rows show in the first screen (was two, beside the panel). On phones each card loses two cells (Sponsor, Eligibility), so it is shorter.

**Tests:** keyboard: Enter on a title opens the panel and focuses its title, Esc closes it and returns focus to the row, Filter toggles `aria-expanded`, and a filter shows "(1 on)", a chip and "Showing 4 of 7…". axe 0 on 7 states and the 16 flow states at 1440 (32 flows run); flows 0 errors; no overflow; focus 0 issues; touch audit unchanged; pytest 304/5, sha unchanged, guard diff empty, CSP clean, wording counts unchanged.

| # | Dimension | Before (independent scale) | After | Evidence |
|---|---|---|---|---|
| 1 | Visual | 7 | 7.5 | One quiet toolbar; table with room |
| 5 | Layout | 7.5 | 8 | Results first screen holds the list |
| 6 | IA | 7 | 8 | One "Results", one note, funnel without side counts |
| 7 | Task | 7.5 | 8 | Scan the full table; open detail on demand |
| | **Weighted** | **74.7** | **77.2** | Estimate; not re-reviewed. Gates fail |

---

## D-18: Even funnel figures (owner decision, 2026-12-06)

**Decision:** the Home funnel figures (787 / 253 / 15 / 7) share one size. This reverses the distinctiveness pass, where the figures stepped down in size left to right. The narrowing now reads from the order and the column rules, not from size.

**Change (`app.css`):** one token `--fig: clamp(46px, 5.6vw, 84px)` (the former "253" size), Sora 400, line height 0.9, tabular numerals, one baseline. The three per-figure sizes and the fixed-height wrapper at ≤520 are removed, as is an unused 16 px side-count rule in the Results counters. Labels are one role (Inter 600, 16 px), descriptions one role (15 px). The section heading (Home section role) and the note "Figures from the recorded example search." (metadata, 14 px) already sat on documented roles.

**Other pages:** the Results counters already use one size (24 px) since iteration 7. Methodology has no funnel figures.

**Docs:** `DESIGN.md` (signature idea and type table), `docs/brand/BRAND_KIT.md` (type table). `brand-kit.html` never listed the stepped sizes. `docs/redesign/REDESIGN.md` keeps the earlier pass as history.

**Verified:** Home at 1920 / 1440 / 1024 / 768 / 390 / 320 (`docs/redesign/screenshots/loop/funnel-type/`): equal figures on one baseline and labels in one row at 1440; the size holds in the single column at 320. axe 0; no overflow; pytest 304/5, sha unchanged, guard diff empty, CSP clean, wording counts unchanged.

---

## About page, Lucide icons, illustrations (owner request, 2026-12-06)

**Request:** label Methodology as "About"; the page covers what the site does, how it does it and the methodology; visuals from an open-source illustration source; icons from Lucide only; link the technical documentation and the PRD.

**Owner answers:** link the public repository; open-source illustrations (not photographs); download approved; About page plus Lucide sitewide.

| Change | Where |
|---|---|
| Nav label "Methodology" → "About" on every page header and compact footer; full footer keeps "Methodology" → `about.html#rating` | all pages |
| h1 "About SIGNAL", lead names the three parts; side index groups How fit is rated, Evidence, What people decide and Limits under "Methodology" | `about.html` |
| New "Documentation" section: technical documentation (on site), PRD v0.2, architecture, AI/people boundaries, source code, each with one line; GitHub links marked with the Lucide external-link icon | `about.html` |
| Technical page "12. Links": file names become links; "address given in the course submission" replaced by the repository link | `technical.html` |
| Four unDraw illustrations (File Search, User flow, Detailed Answer, Reviewing Design), recoloured to tokens only, people monochrome; header and three section heads; credit line | `assets/illustrations/`, `app.css` |
| Status glyphs (!, ✓, ×, ?), the funnel arrow, the chip "×" and the pipeline markers replaced with Lucide icons (package files, ISC licence copied) | `assets/icons/`, `app.css`, `app.js` |
| Find funding option icons updated to current Lucide geometry (file-text, search) | `match.html` |

**Not done, on purpose:** no padlock or shield illustration for privacy (it would suggest a security certification); the repository links point at branch `latest/main-2026-11-29`, whose four documents were checked byte-identical to this repo's copies.

**Verified:** `docs/redesign/screenshots/loop/about-page/` (About, technical, Home, Results, detail, validation at 1440 / 1024 / 768 / 390): axe 0; 32 flows, 0 errors, axe 0 on the 16 at 1440; no overflow; pytest 304/5, sha unchanged, guard diff empty; CSP: 0 inline styles or scripts, 0 external resources, links only to grants.gov and the project repository; wording counts unchanged.

## Iteration 8: Trust pass (owner decisions D-19 to D-22, 2026-12-06)

**Inputs:** `docs/research/TRUST-STUDY.md` (10 finance and funding platforms; audit findings T-1 to T-10) and the standardised spec, adopted as `DESIGN.md` ("Standard v2"; the loop-era spec stays in git history). The guided-form section moved into it as §8a. The draft already reflected the About page, illustrations and Lucide decisions (b17985a); four rows were corrected to match the code (Lucide eligibility and notice icons, inline Lucide copies, §8a reference).
**Screenshots:** before `iteration-08-before/` (1440, 390, at b17985a); after `iteration-08/` at all nine widths (1440/768/390 committed) and flows.

| ID | Rank | Change | Status |
|---|---|---|---|
| T-1 / D-20 | P0 | Header chip in live mode reads "Source: Grants.gov (federal)"; no dot in either mode ("Recorded example" text unchanged) | Verified (`home`, `about`) |
| T-2 | P0 | `#provenance` moved under the h1 on Results (after the context line) and Deadlines, metadata size. Same text and date from the run data. The "share no words with your entries" count moved into the About-these-results body so the line stays one sentence | Verified (`results-recorded`, `calendar-recorded`) |
| T-3 / D-19 | P1 | Home display `clamp(40px, 4.4vw, 64px)`; figures `clamp(40px, 3.8vw, 56px)` (44 under 620), still one size; About h1 back to the 40 px page title; About h2 to the 24 px sub-head; Home section heads 28 (22 under 620); footer sign-off logo ≤ 200 px, tagline Sora 400 26 px (22 under 620) | Verified (`home`, `about`, footers) |
| T-4 | P1 | Review: one "Before you search" list (heading plus four items in one style: the verbatim privacy notice, public information only, the recorded-example offer, the run note). The access panel stays a control above it | Verified (`match-review`) |
| T-5 | P1 | Each "What you can rely on" item ends with a link: How a search works, How evidence is checked, See it in the recorded example, How fit is rated | Verified (`home`) |
| T-6 | P2 | "Last reviewed 6 December 2026" under the About h1. No rubric version added: none is in page data | Verified (`about`) |
| T-7 | P2 | 502: engine message verbatim, then "No results were saved. Your entries are still here. The recorded example shows what a completed search looks like." ("Your entries are still here." added after the independent review, for §9.6 point 4) | Verified (`match-error-502`) |
| T-8 / D-22 | P2 | Utility strip left line "FORGE SIGNAL · Federal funding · Pilot release" on all 8 pages; "© 2026–2030 Shazia Yaqub." unchanged | Verified (wording counts) |
| T-9 | P3 | Detail panel: height = viewport minus header; when a person opens a row on a wide screen the page scrolls so the panel sits at its sticky position (812 px visible at 1440×900, was about 350) and the row stays in view | **Partly fixed.** When "Why it matches" is long (rows 1 and 2 of the recorded run), the first quote still runs past the bottom and needs the panel's scroll |
| T-10 / D-21 | P3 | About › Limits ends: "The sponsor's announcement is the authority, so check it before acting on any result; reviewers can reach the project owner through the ITOM 6216 course." No email | Verified (`about`) |

**Found in checks (fixed):** the shorter "About" link in the compact footer was 37 px wide on phones, and the Documentation links 26 px tall; both now 44 px under 760 px.

**Independent review** (fresh agent, screenshots only, DESIGN.md §0 as an extra lens; it did not see my scores): **79.9**. Visual 8, brand 7.5, type 8, colour 8, layout 8, IA 8.5, task 8, components 7.5, responsive 8, accessibility 8, edge states 8.5, trust 8. Gates fail (total; brand and components 7.5).

| # | Reviewer finding | Decision | Status |
|---|---|---|---|
| R8-1 | P1 Admin "Responding" with a green dot (D-20) | Lucide circle-check / circle-alert beside the word; no dot | Fixed |
| R8-2 | P1 Live provenance "Read live from Grants.gov for this search" has no time | Adds "on {date, time}" from the run data (`source.retrieved_at`, else the run's own time); nothing when the data has none | Fixed |
| R8-3 | P1 Scope line hidden under 1024 px on Find funding (§8a hides it; §0.2 wants it where a search starts) | The spec contradicts itself: **owner decision** | Open |
| R8-4 | P1 After a 503 budget error, "Find funding" stays the primary | Behaviour change to the error state; next pass | Open |
| R8-5 | P2 502 does not say entries are kept | Added "Your entries are still here." | Fixed |
| R8-6 | P2 Home quote about 32 px, above the 28 px section head | `clamp(20px, 1.8vw, 24px)` | Fixed |
| R8-7 | P2 Eligibility icon in rows drawn as a tinted dot | Old glyph rules outranked the Lucide mask; removed, one 16 px icon everywhere | Fixed |
| R8-8 | P2 Detail panel clipped | See T-9 | Partly fixed |
| R8-9 | P2 Header logo shifts 120 px between 1200 and 1440 containers | Next pass | Open |
| R8-10 | P3 "Rated Excluded" casing, raw calculation values, mixed date formats, "up to"/"Up to", no h1 on `results-no-run`, dummy-mode suffix after the required sent wording | Engine text left alone (owner decision if changed); the rest next pass | Open |

**Tests:** pytest 304 passed, 5 skipped; recorded-run sha unchanged; guard diff empty; CSP: 0 inline styles or scripts, 0 external resources, links only to grants.gov and the project repository; wording counts unchanged (disclaimer 8). axe 0 on every captured state and the 16 flow states at 1440; 32 flows, 0 errors; no overflow; `clip.js` lists only hinted tables; `focus.js` 0 issues; touch: nothing under 44 px under 760 px except the 24 px checkbox inside its label.

| | Independent review (iteration 8 as captured) | After R8 fixes (estimate) |
|---|---|---|
| **Weighted** | **79.9** | **80.5** (components 8, trust 8.5; not re-reviewed). Gates fail: brand 7.5 |

## 1,376 against 787: provenance gap explained (owner decision, 2026-12-06)

**Decision:** explain on Results, in one sentence, why the provenance line says 1,376 records while the funnel says 787 announcements read (final report §17 item 4). Reason given: figures that disagree across pages without explanation cost trust (marketing-sites audit §7).

**What each number counts (traced, not assumed):**
- **1,376** is `source.records` in the run: `store.provenance()` returns `status()["opportunities"]`, the count of every row in the stored copy. `store.ingest()` lists statuses `("posted", "forecasted")` by default (also the default of `scripts/ingest.py`).
- **787** is `counters.opportunities_listed`: `pipeline.run_match()` lists `settings.opportunity_statuses or ("posted",)` from the same copy (`store.stored_lister` filters rows by status).
- The owner's technical documentation already says so: "Ingest stores both posted and forecasted records, but a search reads only the posted ones" (`technical.html` step 0).
- **Not stated, on purpose:** the 589 difference is not called "forecasted". The same documentation says records that disappear from Grants.gov stay in the copy, so the run data does not prove what every one of the 589 is.

**Change (`app.js` `provenance()`, stored-copy branch only):** after "(1,376 records)." the line adds "The copy holds posted and forecasted announcements; a search reads only the posted ones, 787 of them here." Both figures come from the run data. The sentence appears only when both are present and the listed count is smaller, so a live pull or a copy with no difference reads as before. It also shows on Deadlines, which uses the same line.

**Verified:** `docs/redesign/screenshots/loop/provenance-gap/` (Results recorded, fixture-live and detail; Deadlines recorded and fixture-live, at 1440 / 768 / 390 / 320; 1440, 768 and 390 committed): axe 0 on 5 states; no overflow; pytest 304/5, sha unchanged, guard diff empty, CSP clean, wording counts unchanged. Final report §17 item 4 marked decided.

---

## Two shells: marketing site and product (overview request, 2026-12-06)

Branch `site/two-shells` (commit A, 7cb0cf7, applied review 20's R-1 to R-11 to the docs). This entry is commit B. Screenshots: `docs/redesign/screenshots/loop/two-shells/`.

| Change | Where | Status |
|---|---|---|
| Marketing header (logo → Home; How it works, About, For reviewers; one "Open SIGNAL" button → Find funding; no source stamp) on Home, How it works, About, For reviewers | 4 HTML pages, `app.css` | Verified: exactly 4 pages carry `data-shell="marketing"` |
| Product header (logo → Home; Find funding, Results when a run exists; source stamp; quiet "About SIGNAL" link, hidden ≤ 520 px) on Find funding, Results, Deadlines, Alert review. Find funding keeps its guided header and "Leave search"; `.runnav` unchanged | 4 HTML pages, `app.css` | Verified: exactly 4 pages carry `data-shell="product"` |
| New `how-it-works.html` (`data-page="how"`): About's `#how`, `#rating`, `#trust`, `#people` moved word for word, same IDs, About's layout and sticky index, verbatim disclaimer footer | new page | Verified: the four sections match `main` byte for byte; About and How it works share no section heading (About: What it does, Limits, Data and privacy, Pilot status, Documentation; How it works: How a search works, How fit is rated, Evidence and eligibility, What people decide) |
| About keeps `#what`, `#limits`, `#data`, `#built`, `#docs`; new lead pointing to How it works; index retitled | `about.html` | Verified |
| Links: every `about.html#how|rating|trust|people` repointed (Home principles, "Read the methodology", footer Resources "How it works" and "How fit is rated", formerly "Methodology") | all pages, admin footer | Verified: none left in HTML or `app.js` |
| Old anchors: `app.js` sends `about.html#how|rating|trust|people` to `how-it-works.html` with the same anchor | `app.js` | Verified in the browser and in the `about-old-anchor` capture |
| Home hero primary button "Open SIGNAL" → `match.html`; "Explore an example" kept | `index.html` | Verified |
| Phone Figure 44 → 40 px, so it no longer exceeds the 40 px phone Display (review 20) | `app.css`, `DESIGN.md` §4 | Verified |
| `DESIGN.md` §1a "Surfaces"; decision-index row; BRAND_KIT footer Resources; TECHNICAL_DOCUMENTATION label note; page table in `public/signal/README.md` | docs | Done |
| `ui-capture.js`: states `how-it-works` and `about-old-anchor` | tools | Done |

**Checks:** pytest 304 passed / 5 skipped; recorded-run sha unchanged; guard diff unchanged (only the deploy.yml comment from commit A); CSP clean; disclaimer on 9 files (eight content pages + admin), other required wording unchanged. Capture of 9 states at 1440/1024/768/390/320: 45 shots, 0 errors, axe 0. Flows: 32 states, axe 0, no overflow (console lines are the intended 4xx/5xx fixtures). `overflow.js` clean; `focus.js` 0 issues; `touch.js` nothing under 24 px; `clip.js` lists the rubric table on How it works at 320, the same hinted table that scrolled on About before. Link crawl of all pages: no missing file or anchor (the only hits are the admin `<base>` tag and `match.html#review`, a step hash).

**Kept on purpose:** the group label "Methodology" inside How it works' own index (it groups the three method sections); the footer label "Technical documentation" while the marketing nav says "For reviewers".

## Iteration 9: Polish from the reference study (owner decision D-24, 2026-12-06)

Study: `docs/research/REFERENCE-STUDY.md` (Ramp, Linear, Attio, Elicit, measured and read; owner: "Yes, apply all", cool neutrals kept). Branch `site/polish`, cut from `main` cdb11f9. Screenshots: `docs/redesign/screenshots/loop/iteration-09/`.

| ID | Change | Where | Status |
|---|---|---|---|
| A-1 | Product-first hero: the real recorded result (`#homecard`, same `homeSpecimen()`) framed beside the headline at ≥ 1024 px, below the actions under that; the separate specimen section is gone and its heading is now the frame caption. If the recorded run cannot load, the frame hides and the hero is one column | `index.html`, `app.css`, `app.js` (one line in the load-failure path) | Verified at 1440, 1024, 768, 390, 320; fallback checked with the recorded file blocked |
| A-2 | Fewer rules: no hero bottom border; inside the frame the specimen has no 2 px ink top rule or outer hairlines | `app.css` | Verified |
| A-2 | `--line` #DDE2E7 → #E5E9ED (1.22:1; dividers only; control edges keep `--border-control` 3.21:1) | `app.css` `:root` | Verified |
| A-3 | `--text-3` aliased to `--text-2` (#56616D, 6.31:1): three text levels | `app.css` `:root` | Verified; contrast only rises |
| A-5 | New `--shadow-frame` (ink-derived ring plus soft long shadow), used only by the hero frame | `app.css` | Verified |
| P5 | Medium weight for table headers and labels | — | No change needed: `th`, `.toolbar label` and `.field > label` were already 500 |
| D-19 | Hero h1 fixed at 56 px from 1024 px up (inside D-19's 56–64; the mock gave about 41 px at 1024); 40 px under 1024 as before. Measured: 56 px and two lines at 1280–1920, three lines at 1024; no overflow (overview condition, follow-up commit) | `app.css`, `DESIGN.md` §4 | Verified |
| §6 | `--shadow-frame` recorded as the only shadow on a resting surface and the one exception to "hairlines over boxes"; `--shadow-pop` stays for floating menus and the mobile detail view | `DESIGN.md` §6 | Done |
| A-4 | Results provenance block | — | Not changed: it is required next to the data (D-20, T-2); shortening it is an owner decision |

**Checks:** pytest 304 passed / 5 skipped; recorded-run sha unchanged; guard diff against `main` empty; CSP clean; wording counts unchanged (disclaimer 9). Capture of 9 states at 1440/1024/768/390/320: 45 shots, 0 errors, axe 0. Flows: 32 states, axe 0, no overflow. `overflow.js` clean; `focus.js` 0 issues; `touch.js` and `clip.js` show only the known items (24 px confirm checkbox; hinted tables at 320/390).

**Score (independent scale, estimated, not re-reviewed):** about 81.5 (from 80.5). The gain is in brand, visual and first-screen task clarity on Home; Results changes are subtle. Gates still fail (brand below 8 on that scale).

## Score history

| Iteration | Score | Lowest dimension | Gates |
|---|---|---|---|
| Baseline | 70.9 | Responsive 5 | fail |
| Iteration 1 | 76.2 | Component consistency 7, Responsive 7 | fail |
| Iteration 2 | 77.8 | Visual, type, layout, components, responsive, a11y 7.5 | fail |
| Iteration 3 | 79.9 | Layout 7.5, Responsive 7.5 | fail |
| Guided search | 81.7 | Responsive 7.5 | fail |
| Guided G1 | 82.3 | Responsive 7.5 | fail |
| Guided G2 | 82.7 | Responsive 7.5 | fail |
| Guided G3 | 83.3 | Responsive 7.5 | fail |
| Guided G4 | 83.7 | Responsive 7.5 | fail |
| Iteration 4 | 84.7 | Brand, type, layout, components 8 | fail (total) |
| Iteration 4, independent review | 70.5 | Task, components, responsive 6.5 | fail |
| Iteration 5 | 74.2 (independent scale, estimated); 85.7 (own scale) | Visual, brand, layout, IA 7 | fail |
| Iteration 6 | 74.7 (independent scale, estimated) | Visual, brand, IA 7 | fail |
| Iteration 7 | 77.2 (independent scale, estimated) | Brand 7 | fail |
| Iteration 8, independent review | 79.9 | Brand, components 7.5 | fail |
| Iteration 8, after fixes | 80.5 (independent scale, estimated) | Brand 7.5 | fail |
| Iteration 9, polish (D-24) | about 81.5 (independent scale, estimated) | Brand 7.5 | fail |

## Recommendations requiring owner approval
- **Career stage default: decided by the owner (2026-12-06): "Keep Not stated."** The guided form defaults career stage to "Not stated" (sent to the engine literally); the old form defaulted to "Established investigator". No code change.
- **Element IDs on Find funding (for the record).** `DESIGN.md` §14 asks for approval before ID changes that `app.js` or the backend depend on. `#stage` and `#horizon` became radio groups named `stage` and `horizon`; `app.js` was changed with them and the backend is unaffected (request bodies verified per mode). `runactions`, `src-label` and `sys-status` were removed from this page only.
- **B-19: decided by the owner (2026-12-06): "Tier only in calculation."** The fit word and bars appear everywhere; the rubric tier appears only inside "How this fit was calculated". Presentation only: rubric, fit values, API fields and element IDs unchanged. `DESIGN.md` §7 and `BRAND_KIT.md` §6 updated.
- **Logo direction (brand kit Q6)** is still open and is not touched by the loop.
- **"Update before grading." on For reviewers** (`technical.html`, section on pilot spend): the independent reviewer flagged a note to yourself on a public page. It is your text and a figure only you can confirm, so it is left as is for you to update or remove.
