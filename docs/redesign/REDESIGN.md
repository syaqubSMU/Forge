# FORGE SIGNAL interface redesign

> **Historical document (banner added 6 Dec 2026).** This records the first local redesign pass (`redesign/ui`). It is superseded by the design loop (`DESIGN-REVIEW.md`, `docs/redesign/FINAL-REPORT.md`), merged into `main` on 6 Dec 2026 (D-23), so "not deployed" and "no git remote" no longer hold. Where it differs from `DESIGN.md` (for example the rubric tier beside the fit word, reversed by D-15), `DESIGN.md` wins.

Status: **implemented and verified locally. Not deployed.** The work lives on branch `redesign/ui` in `~/Developer/forge-signal-ui`. That copy has no git remote. Production (Render, GitHub Pages, the Forge repository) was not touched.

Local preview: http://127.0.0.1:8772/ (launch config "forge-signal-ui"; local SQLite and mock model; admin token and salt kept outside the repo)

Baseline: `6bacb0d` is an unchanged archive of `latest/main-2026-11-29` at `86a224f`.

---

## 1. Visual direction

The direction is editorial modernism for a research tool. It should read like a well-edited reference work, not a marketing site.

- **One action colour.** Trust Blue `#244B70` marks everything you can act on: primary buttons, links, the selected row and focus rings.
- **Coral `#E98262` is evidence, not decoration.** It appears in only three places:
  - the rule beside a quote found word for word in an announcement
  - the underline on `mark`
  - the hero specimen's quote
- **Your own words get a grey rule.** A quote from what you typed has a grey rule instead of coral, so evidence from the sponsor is never confused with evidence from yourself.
- **Typography.**
  - Sora for headings and Inter for everything else. Both are self-hosted (OFL) and both are variable fonts.
  - Sentence case throughout. Tabular numerals for dates, amounts and counts.
  - IDs use Inter with tabular numerals, not a monospace face.
- **Borders, not shadows.** Panels are separated by 1 px rules on a cool canvas `#F8F9FA`. There is no gradient wash and no card grid.
- **Show the product's real output.** The home hero shows a real rated result from the recorded run, the sentence that rating rests on, and the next step. There is no mock dashboard and there are no invented numbers.
- **Each status has its own look, never colour alone:**
  - Fit is a three-bar meter plus a word (High / Medium / Low), with the rubric tier beside it.
  - Eligibility is a symbol plus a word: ✓ Eligible, × Not eligible, ? Needs verification.
  - Status is plain text.

Fit is never shown as a percentage, score or probability.

**References.** The cosmos.so links in the brief render blank without a signed-in session. Their look was not guessed, and no reference site's styling was copied.

**Logo.** The logo SVGs are unchanged and keep their own colours (`#213159`, `#F04B4C`, `#3D6098`). The interface palette (Trust Blue and coral) sits beside the logo; it does not recolour it.

## 2. Design system (`public/signal/app.css`)

| Token | Value | Use |
|---|---|---|
| `--ink` | `#18232D` | headings, strong text |
| `--text` / `--text-2` / `--text-3` | `#2E3A45` / `#56616D` / `#68737D` | body, secondary, metadata (all ≥ 4.5:1 on canvas) |
| `--canvas` / `--surface` / `--sunk` | `#F8F9FA` / `#FFFFFF` / `#F1F4F6` | page, panels, wells |
| `--line` / `--line-2` | `#DDE2E7` / `#C5CDD5` | dividers, input borders |
| `--brand` / hover / `--brand-tint` | `#244B70` / `#1B3A58` / `#EAF0F6` | actions, focus, selection |
| `--coral` | `#E98262` | verified-quote rule only |
| success, warning, error, info | fg/bg/line triples | alerts, eligibility symbols |

**Type scale**

| Role | Size |
|---|---|
| Display (home only) | `clamp(48px, 7vw, 96px)`, Sora 400 |
| Page title | 40 px, Sora 400 |
| Section | 24 px, Sora 500 |
| Body | 16 px |
| Table and labels | 15 px |
| Metadata | 13 px (nothing smaller) |

**Spacing.** A 4 px base: `--s1` … `--s9`.

**Radii.** 4 px small, 6 px for controls, 8–12 px for panels.

**Motion.** 100–200 ms, only for things the user triggers. `prefers-reduced-motion` removes it.

**Components.** All are CSS classes plus small helpers in `app.js`.

- **Shell:** header, status chip, recorded-example strip, run navigation (Results / Deadlines / Alert review), footer.
- **Controls:** buttons (primary, secondary, quiet, small), fields with hint and error, segmented control (native radios), disclosures.
- **Messages:** alerts (error, warning, success, info, waiting), empty states.
- **Indicators:** fit meter, eligibility symbol, tags.
- **Evidence:** quote blocks (verified / your input), the "How this fit was calculated" disclosure.
- **Data and layout:**
  - tables, which stack into labelled cards below 760 px
  - results toolbar, filter chips
  - detail panel
  - agenda table
  - review layout
  - methodology document layout with pipeline
  - admin status table

## 3. Information architecture

```
Home ─┬─ Find funding (match.html) ── search ──▶ Results ─┬─ Deadlines (calendar.html)
      │                                                    └─ Alert review (review.html)
      ├─ Explore an example ─────────────────────▶ Results (recorded mode, labelled on every page)
      └─ Methodology (about.html) ── For reviewers (technical.html)
/admin (admin/index.html): not linked in the public navigation; settings.html redirects there
```

- **Main navigation:**
  - Find funding
  - Results, shown only once the tab has a run or the recorded example
  - Methodology
- **Run pages:** Results, Deadlines and Alert review share one run navigation, plus an "Edit search" link (or "See the input used" in the recorded example).
- **Settings:** the old page showed sample values as if they were real. It now redirects to `/admin`. `/admin` is reachable only by typing the URL. Its two parts:
  - **Status checks:** live, read from public endpoints only.
  - **Admin API table:** every operation is marked Planned or Not built. There is no token field anywhere in the site.

## 4. Flows

```mermaid
flowchart TD
  A[Home] -->|Find funding| B[Find funding form]
  A -->|Explore an example| R[(Recorded run)]
  B --> V{Fields valid?}
  V -- no --> VE[Inline errors, focus first field, nothing searched]
  V -- yes --> AC{Access code needed?}
  AC -- yes, missing/invalid --> ACE[Access card explains; search button held] --> B
  AC -- open or accepted --> P[Processing: elapsed timer, Stop waiting, recorded example after 60 s]
  P -->|200| D[Done: n rated → Review the results]
  P -->|429 / 403 / 503 / 413| LE[Engine's own message verbatim + recorded example offer]
  P -->|502| NE[Nothing could be rated: entries kept, recorded example offered]
  P -->|network / abort| NW[Says the search may still finish; entries kept]
  D --> RS[Results workspace]
  R --> RS
  RS --> DT[Detail panel: verdict, facts, why, evidence, eligibility, next steps]
  DT --> CAL[Deadlines agenda + .xlsx/.ics]
  DT --> REV[Alert review]
  REV --> CF{Recipient valid and box ticked?}
  CF -- no --> WHY[Button disabled, reason shown]
  CF -- yes --> SIM[Review and confirm simulated alert]
  SIM --> OK[Alert recorded. No email was sent.]
  SIM --> ERR[Alert not recorded: reason; draft kept]
```

```mermaid
flowchart LR
  S[Results table] -- click row / Enter on title --> W{Viewport ≥ 1100 px?}
  W -- yes --> P1[Side panel, first row pre-selected, sponsor and status columns tucked away]
  W -- no --> P2[Full-screen dialog: focus trapped, Esc closes, focus returns to the row]
  P1 & P2 -- ↑ ↓ buttons --> N[Previous / next within current filter and sort]
```

## 5. Edge-case matrix

| Case | Where | What the user sees | Verified |
|---|---|---|---|
| Required field empty | Find | Inline error under each field, summary alert, focus on first field, "Nothing was searched" | screenshot `match-validation` |
| Access code required / invalid / expired / withdrawn / used up | Find | Access card with the engine's message; search held until resolved; recorded example offered | existing logic kept verbatim |
| Too many attempts, run in progress, hourly/public/daily cap, budget paused or reserved | Find | Engine text shown verbatim with the recorded example offer | existing logic kept verbatim |
| 413 request too large | Find | "Request too large" plus the engine's message | logic kept |
| 502 nothing could be rated | Find | Says announcements were retrieved but none assessed, entries kept, recorded example button | screenshot `match-error-502` (mock model) |
| Network down | Find | "The SIGNAL server could not be reached. Your entries are still here…" | logic kept |
| User stops waiting | Find | Says the search may still finish and count against limits | logic kept |
| Slow search | Find | Elapsed timer; at 20 s "still working"; at 60 s recorded example offer; cold-start note keyed to the health check only | screenshot `match-processing` |
| No run in this tab | Results / Deadlines / Review | Empty state with "Find funding" and "Explore an example" | screenshot `results-no-run` |
| Nothing checked / nothing rated | Results | Explains which (no term overlap vs nothing in window vs all excluded), suggests next search | logic |
| Filters match nothing | Results | "No results match these filters", count of what is still there, chips to remove | screenshot `results-filter-empty` |
| Every row Needs verification | Results | One note above the table instead of repeating it on each row | screenshot `results-recorded` |
| Missing award / deadline / status | Results, detail, Deadlines | "Not stated"; award column only appears if any row has an amount; no date is guessed | screenshots |
| Deadline passed | Results, Deadlines | "Passed" in error colour, worded, not colour alone | logic |
| Source failures | Results | "Could not be read (n)" list, never dropped silently | logic |
| Recorded example | All run pages | Labelled strip under the header with recording details and "Leave the example"; downloads explained as unavailable; alert says nothing was recorded or sent | screenshots `*-recorded` |
| No High/Medium results | Review | Empty state; draft and form hidden | logic |
| Invalid recipient / box not ticked | Review | Button disabled with the reason beside it | screenshot `review-*` |
| Alert confirmed | Review | "Alert recorded. No email was sent. … is recorded in the run log as the recipient." | engine dummy mode |
| Alert endpoint fails | Review | Error alert, draft kept | logic |
| Static copy without engine | /admin | "Not available: this copy of the pages has no engine behind it." | logic |

## 6. Page-by-page changes

- **Home:**
  - The hero is now a two-column editorial layout. Left column: headline, two actions, coverage line. Right column: a real rated result from the recorded run with its verified quote, labelled as a recorded example for a fictional researcher.
  - Three numbered steps follow (a genuine sequence), then "What you can rely on".
  - The hero video was removed from the page. The asset file is kept.
- **Find funding:**
  - Researcher / Project / Keywords is a native radio segmented control. Entries are kept when switching modes.
  - Constraints show fixed coverage: Federal searched, State and Foundation "Not yet searchable". The misleading "all sources" select was removed.
  - Lead time and minimum fit moved into "Advanced criteria".
  - The privacy and logging notice sits next to the action.
  - A side rail explains which steps are code, which use the AI model, and which are yours.
- **Results:**
  - Table-first workspace, with the search context and real counters at the top.
  - One "screening, not decisions" line, with detail in a disclosure.
  - Search, plus filters for fit, eligibility, status and sponsor, filter chips and sort.
  - Detail panel. Its sections:
    - verdict and facts (sponsor deadline with days left, internal deadline, award, status)
    - why it matches
    - evidence split "From the announcement" / "From your entries"
    - how the fit was calculated (factors, rules fired, adjustments, discarded quotes)
    - eligibility check
    - next steps
  - Excluded items are in a disclosure.
- **Deadlines:**
  - A single agenda table grouped by month, plus "No fixed deadline".
  - Sponsor deadlines are marked with a filled dot, internal deadlines with an outlined diamond, and every column carries text.
  - The three overlapping panels became one "Closer than your internal deadline" alert.
- **Alert review:**
  - A "Simulated sending" tag, an editable draft, the recipient, and a confirmation box.
  - The button reads "Review and confirm simulated alert".
  - The side list shows what is included, what is left out (Low) and what is excluded (as a count).
- **Methodology** (about.html):
  - Sections: what it does, pipeline (code / AI model / person), rubric tiers table, evidence and eligibility, division of work, limits, data and privacy, pilot status.
  - No accuracy claims. Learning mode is stated as planned, not built.
- **For reviewers** (technical.html): new header and footer only. The content is unchanged.
- **/admin:** new page, described in section 3.

## 7. Modified files

All under `public/signal/` unless noted.

| File | Change |
|---|---|
| `app.css` | rewritten: tokens, components, responsive and print rules |
| `app.js` | rewritten renderers: shell, home specimen, results table and detail panel, agenda, review, /admin status. API calls, access-code system, live-run error branches, recorded-mode loading, wake check and example filler kept |
| `index.html`, `match.html`, `results.html`, `calendar.html`, `review.html`, `about.html` | new markup on the shared shell |
| `technical.html` | header and footer replaced, redundant label above the heading removed; content unchanged |
| `settings.html` | now a redirect to `admin/` |
| `admin/index.html` | new |
| `assets/fonts/*` | new: Inter and Sora variable woff2 (Latin) + OFL licences |
| `docs/redesign/**` | new: this report, capture tool, before/after screenshots |

**Unchanged** (verified by `git diff 6bacb0d`):
- `backend/**`
- `recorded-run.js`
- `config.js`
- `mock-data.js`
- `technical.js`, `technical.css`
- `.github/**`
- all deployment configuration

## 8. Verification

| Check | Result |
|---|---|
| Backend tests (`pytest -q` in this copy) | **304 passed, 5 skipped** (same as baseline) |
| Screenshots | 23 states × 6 viewports (1440, 1280, 1024, 768, 390, 320) = 138 after, 138 before |
| axe-core 4.14.1 (wcag2a/aa, 21aa, 22aa) at 1440 on all 23 states | see `screenshots/after/axe.json`; 0 violations at last run |
| Horizontal overflow at 320 / 390 / 768 / 1024 on all 8 pages | none (wide tables scroll inside a focusable, labelled region) |
| Detail dialog below 1100 px | role=dialog, aria-modal, focus moves to title, Tab stays inside, Esc closes, focus returns to the row's title button |
| Desktop workspace | first row pre-selected; filter "Low" → "Showing 2 of 7", panel says "1 of 2", one chip; sort by deadline orders by close date |
| `/admin` | `/admin` → 307 → `/admin/`; health, access mode and notice filled from public GETs |
| Paid AI searches | none run. Success states use the recorded run or a QA fixture injected by the capture script (never shipped); the 502 state comes from the local mock model |
| Email | dummy mode only; no email sent |
| Isolation | redesign copy has no remote; session Forge clone clean at `2592e20`; `~/Developer/forge-signal` clean at `7719da7`, untouched; the :8771 audit server untouched |

**Local-only setting.** To show the open-access layout, `require_access_code` was set to false in the redesign copy's local database only, through the local admin API. Production settings were not read or changed.

## 9. Accessibility

Built in:
- A skip link on every page.
- One `h1` per page and landmarks throughout.
- A 2 px Trust Blue focus ring with offset.
- Native controls (radios, selects, checkboxes, details).
- Every status carries a word, so it never depends on colour alone.
- Tables use `caption`, `th scope` and `colgroup` rows.
- Stacked mobile rows label each cell.
- Live regions for search progress and results counts.
- Errors are linked by `aria-describedby` and marked `aria-invalid`.
- Hit areas of at least 24 px (the WCAG 2.2 AA target size). Text contrast is at least 4.5:1 for all text tokens.
- Reduced motion is respected.

Findings and limits:
- axe ran at 1440 only. The other widths were checked for overflow and by eye in the screenshots.
- No screen-reader walkthrough (VoiceOver or NVDA) was done. A person should do one before this is presented as accessible. The Methodology page says so.
- Stacked mobile results hide `thead` and rely on `data-label` pseudo-content, which most screen readers announce. This needs a real screen-reader check.
- 200 % zoom was not tested separately. The 320 px captures, which match the reflow test (1280 px at 400 %), stand in for it.

## 9a. Form design check

The Find funding form and the alert form were checked against Designlab's "Form UI Design: 36 Tips & Best Practices" (2022), at the owner's request.

| Practice | Status |
|---|---|
| One column, labels above fields | Done. The constraints and advanced rows were two columns; they are now one. |
| Group related fields, with headings | Done: Start from / Constraints / Advanced criteria (fieldsets with legends) |
| Placeholder never used as the label | Done. Placeholders only give format examples. |
| Mark optional fields with the word "(optional)" | Done (Positioning rules) |
| Helper text always visible, not in tooltips | Done. Every field has a visible hint linked by `aria-describedby`. |
| No all-caps in form copy | Done |
| Descriptive button labels | Done: "Find opportunities", "Review and confirm simulated alert" |
| Inline validation, with messages that say how to fix | Added. A required field is checked when you leave it after typing, and its error clears as soon as it is fixed; the summary alert goes away once every field is fixed. Submit-time validation is kept. |
| Confirmation step for momentous submissions | Done: the confirmation box is required before the simulated alert |
| Success state after submit | Done (search finished; alert recorded) |
| Native controls | Done: native selects, radios and checkbox |
| Disable submit until valid | Followed only on the alert form, where the reason is shown beside the button. The search button stays enabled so errors can be announced and focused, because disabled buttons cannot be focused and give no reason. The article flags this trade-off too. |
| Radios stacked vertically | Not followed for the mode choice: it is a three-option segmented control, as the brief asked. It uses native radios, so it works with the keyboard and announces its state. |
| Multi-step for long forms | Not needed: one screen, with advanced options collapsed |
| User testing, A/B testing | Not done (no users or traffic in this local copy) |

## 9b. Design critique pass

A second pass checked every page against a list of common generic-design tells.

**Already clean:**
- no all-caps labels
- no middle-dot meta strings, no "→" on links
- no monospace data labels
- no gradients, no decorative shadows, no entrance animations
- numbered markers only on the home steps, which are a real sequence

The only motion responds to something the person does: the detail panel sliding in, the search spinner, and the disclosures.

**Changed:**
- **Methodology pipeline:** it was six narrow boxes in one row (about 14 characters per line). It is now a vertical list. Each step is one row (who does it, the step, what happens), and on phones each row stacks.
- **Line lengths:** Methodology paragraphs and list items are capped at 72 characters, and the results caveat at 80 (it was 96).
- **For reviewers page:** removed the "For reviewers" label above the heading "Technical documentation for reviewers", because it repeated the heading.
- **Search spinner:** it was attached to `h3` and stopped showing after the heading-level fix; it now matches `h2` as well.

## 9c. Distinctiveness pass (branch `design/distinct`)

The owner said the redesign still read as generated. It was reviewed against the brief's product references (Ramp, Linear, Attio, Elicit). Owner choices: no imagery, keep the `#F8F9FA` background, no new colours, a bold front with calm task pages, and a footer sign-off with the logo and tagline.

**What read as generated, and what changed**

| Finding | Change |
|---|---|
| Hierarchy carried by weight: every heading Sora 600, sizes crowded between 12 and 30 px | Size carries it: Sora 400 display up to 96 px, titles 40 px, sections 24 px at 500; body 16 px; nothing under 13 px |
| Home was the default SaaS sequence: split hero, 01/02/03 columns, 2×2 grid | One full-width statement; the 01/02/03 columns became the funnel (the recorded run's own counters 787 → 253 → 15 → 7, stepping down in size); the specimen is set as a results-table row with its quote large beneath |
| "Big number, small label" stat tiles on Results | One funnel line: four narrowing steps with arrows, then the side counts |
| Everything in a 10 px bordered box | Tables, the pipeline, the detail panel, facts, next steps, the calculation, empty states and the confirmation use rules instead: a strong top rule and row hairlines |
| Competing tinted fills (sunk wells, yellow slab, grey nav pills) | The yellow slab is a one-line notice with a glyph; nav and secondary buttons have no grey fills; the brand tint is kept for selection only |
| Footer tonal wordmark | The shipped stacked on-dark logo (unaltered) beside the tagline in Sora 400 (brand kit open question 5, decided) |

**What each reference contributed:** left-aligned, regular-weight display type (Linear); live figures in tabular type (Ramp); edge-to-edge tables and a rule-separated record panel (Attio); evidence-first presentation (Elicit). No styling was copied.

**Verified:**
- axe 0 violations in all 23 states at 1440;
- no horizontal overflow at 320 / 390 / 768 / 1024;
- keyboard order on home, and the results row → detail → Esc returns focus;
- footer links reachable with a white focus ring;
- pytest 304 passed, 5 skipped;
- `recorded-run.js` sha256 unchanged;
- no backend, config or `.github` changes;
- required wording present.

Screenshots: `screenshots/distinct-before/` and `screenshots/distinct-after/` (1920 / 1440 / 1024 / 768 / 390 / 320).

## 10. Limitations

- Federal (Grants.gov) is the only source. State and foundation sources appear only as "Not yet searchable".
- `/admin` is read-only. Every admin operation still requires the `X-Admin-Token` header against the API, as before.
- The backend reports no search stages, so processing shows elapsed time, not a fake step list.
- Live success states were checked against a fixture built from the recorded run, not a fresh paid search. A real live search should be run once on staging after approval.
- The before screenshots record the old /admin as a 404, because that page did not exist.

## 11. Rollback

At the time nothing was deployed, so production needed no rollback. (A reset command that used to be here was removed on 6 Dec 2026: run on `main` it would discard the merged redesign. Undo changes with `git revert`.)

To ship later, after approval:
- Copy `public/signal/` from this branch onto a new branch of the real repository.
- Keep `config.js` and `recorded-run.js` from that branch.
- Deploy to a preview first.
- Run one approved live search there.
- Check exports and the alert.
- Then promote.

## 12. Screenshots

- Before: `screenshots/before/<viewport>/<state>.png`
- After: `screenshots/after/<viewport>/<state>.png`
- Each folder has a `manifest.json`. `screenshots/after/axe.json` holds the accessibility results.

Key pairs to compare:
- `home`
- `match-researcher`
- `results-recorded`
- `results-detail`
- `results-evidence`
- `calendar-recorded`
- `review-fixture-live`
- `about`
- `admin`

To regenerate:

```bash
cd docs/redesign/tools && PW_PATH=<playwright> AXE_PATH=<axe-core> node ui-capture.js after
```
