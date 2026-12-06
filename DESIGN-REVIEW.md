# FORGE SIGNAL design review log

The refinement loop's working record (`DESIGN-LOOP.md` §17). The spec it measures against is `DESIGN.md`, which stays stable. Scores are internal diagnostic judgments made from rendered screenshots and scripted checks. They are not user research, stakeholder approval or accessibility certification. Anything that could not be exercised is marked **Unverified**.

**Environment.** Branch `design/loop`, cut from `design/distinct` (255434b), with one commit per iteration. Pages are served by the offline replay harness on `127.0.0.1:8773`. It runs the real, unmodified backend from this working copy with a scratch SQLite database, the "mock" adapter replaying the recorded run's factor values and quotes, and no network calls. The 8772 preview was not used for any search.

**Evidence tools** (all in the repo or the session scratchpad):

| Tool | What it does |
|---|---|
| `docs/redesign/tools/ui-capture.js` | 23 page states × 9 widths (1920, 1440, 1280, 1024, 900, 768, 600, 390, 320), plus axe (WCAG 2.2 A/AA tags) at 1440. The 502 state is a fixture using the engine's own wording. |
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
| | **Weighted total** | | **70.9** | Gates: **fail** (score < 90; six dimensions < 8; responsive gate fails on clipped essential content) |

### Issues

Severity: P0 = functional, accessibility or trust blocker; P1 = significant usability or hierarchy problem; P2 = inconsistency or moderate weakness; P3 = polish.

| ID | Page | Issue | Sev | Evidence | Proposed fix | Status | Verification |
|---|---|---|---|---|---|---|---|
| B-01 | Results, Deadlines | Tables hide or clip essential columns. Results: sponsor deadline off-screen at 768, clipped at 900 and at 1280 with the panel open; Award clipped at 768. Deadlines clips at 768/900. No scroll cue. | P0 | `clip.js`: results 892>720 @768, 892>852 @900, 782>732 @1280; calendar 910>720 @768. `768/results-recorded`, `900/results-recorded` | Move the card layout up to ≤1023 for both tables. Give the Opportunity column room at 1100–1439 so nothing scrolls | Identified | |
| B-02 | Alert review | A failed send says "…then choose Find opportunities again. Your draft is still here." The search-page instruction leaks into Review and "still here" is repeated. | P1 | `flows/1440/live-review-send-fail` | `api()` gives a context-free network message; the search flow adds its own next step | Identified | |
| B-03 | All | Two container systems: Home, Find funding, Methodology at 1152 px (logo x=144 at 1440), Results/Deadlines/Review at 1392 (logo x=24). The header jumps on Find funding → Results. | P1 | `1440/match-researcher` vs `1440/results-recorded` | Put Find funding (an app page) on the wide shell. Marketing and document pages keep the narrower one, a deliberate "bold front / calm app" boundary | Identified | |
| B-04 | All | Heading roles drift: 8 h2 treatments; panel labels 15 px vs 16 px spec; form sections 20 px vs 24 px spec | P1 | CSS inventory; `1440/match-researcher`, `1440/review-recorded` | Three roles: display section (Sora 400 clamp 28–40), section (Sora 500 24), panel label (Inter 600 16) | Identified | |
| B-05 | Results detail | Evidence, the product's core trust element, starts below the panel fold; the panel ends at the "Evidence" label at 1440×900 | P1 | `1440/results-detail` | Evidence-first order: title → indicators → evidence → why it matches → facts → calculation | Identified | |
| B-06 | Results (no run), short pages | Footer floats mid-viewport with empty canvas below | P1 | `1440/results-no-run` | Body is a min-height 100dvh column; main grows | Identified | |
| B-07 | Find funding | "Constraints" has a trailing rule and 65 px under it; "Start from" has neither | P2 | `1440/match-researcher` | One form-section heading treatment | Identified | |
| B-08 | Deadlines | Every opportunity title is a blue, fully underlined link, a dense wall of underlines; the same titles are ink on Results | P2 | `1440/calendar-recorded` | Table-title links: ink text with a quiet underline that turns Trust Blue on hover/focus | Identified | |
| B-09 | Results, Find funding, banner | Disclosure markers: native triangle (calc), chevron (Advanced, Rated Excluded), "▶" (Recording details) | P2 | `1440/results-detail`, `1440/results-recorded` | One chevron marker for every `details` | Identified | |
| B-10 | Find funding (403) | Access-code panel is the only bordered card; its "See the recorded example" link is indented 13 px off the grid | P2 | `flows/1440/err-403-access` | Hairline section; align the link | Identified | |
| B-14 | CSS | 8 breakpoints (400, 520, 620, 760, 860, 900, 960, 1099) | P2 | `app.css` | Consolidate 860/900 into 960 | Identified | |
| B-15 | Header | Status chip text 12 px at ≤400 | P2 | `app.css:98` | 13 px | Identified | |
| B-16 | Results | Counters line breaks with an arrow at a line start and a dangling divider at 768–900 | P2 | `768/results-recorded` | Grid form up to 1023 | Identified | |
| B-17 | Results (no run) | No h1; the empty state starts with an h2 | P2 | `1440/results-no-run` | Empty-state title becomes the page h1 | Identified | |
| B-18 | Methodology, Admin | Wide data tables scroll horizontally at 320/390 with no cue | P3 | `clip.js` (about 341>288 @320, admin 522>358 @390) | Edge shadow cue on scrollable tables (CSS only) | Identified | |
| B-19 | Results detail | "Medium Strong": fit word next to rubric tier can read as contradictory | P2 | `1440/results-detail` | Needs owner approval (fit wording); see recommendations | Blocked | |
| B-20 | Results 390 | "Edit search" sits above the subnav tabs | P3 | `flows/390/live-results` | Place it after the tabs | Identified | |
| B-21 | Recorded banner 768–900 | "Recording details" and "Leave the example" wrap onto odd lines | P3 | `768/results-recorded` | Let the banner wrap as two clean rows | Identified | |
| B-22 | Alert review | "Simulated sending" tag sits high against the h1 baseline | P3 | `1440/review-recorded` | Align to baseline | Identified | |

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

## Score history

| Iteration | Score | Lowest dimension | Gates |
|---|---|---|---|
| Baseline | 70.9 | Responsive 5 | fail |

## Recommendations requiring owner approval
- **B-19.** The detail and Methodology show the fit word with the rubric tier beside it ("Medium Strong", "High Direct"). Consider a label such as "Medium (rubric tier: Strong)", or show the tier only in "How this fit was calculated". This changes fit wording, so it is not decided here.
- **Logo direction (brand kit Q6)** is still open and is not touched by the loop.
