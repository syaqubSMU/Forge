# Guided funding search

Find funding (`public/signal/match.html`) is now a guided form: one decision per step, a split screen at desktop widths, a sticky Back / Continue bar and a review step before anything is searched. It stays wired to the real engine: the request body is unchanged for every mode, and it was checked against the offline replay harness (127.0.0.1:8773, mock model). No live or paid search was run.

Built on branch `design/loop`, merged into `main` on 6 Dec 2026 (PR #14, D-23). Patterns are in `DESIGN.md` §8a; the passes are logged in `DESIGN-REVIEW.md`.

## 1. User flow

```mermaid
flowchart TD
  A[Home or Results: Find funding / Edit search] --> T
  T["1 Search type<br/>What are you seeking funding for?"] -->|Continue: a type is chosen| D
  T -->|Continue, nothing chosen| T1[Bar: Choose what you are seeking funding for to continue.] --> T
  D["2 Research details<br/>researcher: name, areas, career stage, rules<br/>project: abstract (live counter)<br/>topics: keywords"] -->|Continue: fields valid| C
  D -->|Continue: missing or over the limit| D1[Error under each field, focus on the first, bar: N fields need attention.] --> D
  C["3 Search criteria<br/>deadline window 3 / 6 / 12 months<br/>funding sources (fact)<br/>Advanced: internal deadline, show results rated"] -->|Continue| R
  R["4 Review<br/>groups with Edit, access code, privacy notice"] -->|Edit| D & C & T
  R -->|Find funding| P["Searching for funding<br/>steps and bar hidden, elapsed time, Stop waiting"]
  P -->|results| OK[Your search is finished: Review the results / Edit this search]
  P -->|engine error, network| E[Review step with the engine's own message above it, entries intact, focus on the message]
  E -->|Find funding again| P
  OK -->|Edit this search| R
  D & C & R -->|Back or browser Back| T
```

Each step sets the URL hash (`#type`, `#details`, `#criteria`, `#review`). A deep link opens a step only when the steps before it are complete; otherwise the page opens at step 1.

## 2. Field-to-API mapping

`POST /api/runs` (`backend/app/main.py`, `RunIn`). The guided form adds no field and removes none. Unsupported ideas from the brief (institution, methods, minimum award, sources picker, objectives) are **not** shown, because the engine would drop them silently.

| Step | Control (element) | Sent as | Engine rule | Notes |
|---|---|---|---|---|
| 1 | Search type radios `name=mode` | `input_type`: `pi_name` / `project` / `keywords` | required | No default; Continue asks for a choice. |
| 2 researcher | Researcher name `#pi-name` | `input_text` | 1–4000 characters | Labels the search and the draft alert; not looked up. |
| 2 researcher | Established research areas `#lanes` | `profile.lanes[]`, one per line | ≤40 lines × 300 characters; the engine answers 422 without them | Required in the form. |
| 2 researcher | Career stage radios `name=stage` | `profile.career_stage` | free text ≤200 | Default "Not stated", sent literally. |
| 2 researcher | Positioning rules `#rules` | `profile.positioning_rules[]` | ≤20 × 600 | Optional. |
| 2 project | Abstract `#abstract` | `input_text` | 1–4000 characters | Live counter "X of 4,000 characters". |
| 2 topics | Keywords `#kw` | `input_text` | 1–4000 characters | |
| 3 | Deadline window radios `name=horizon` | `options.horizon_months` 3 / 6 / 12 | 0 < v ≤ 36 | Default 3, the engine default. |
| 3 | Funding sources | not sent | — | A fact, not a control: Grants.gov is the only source. |
| 3 advanced | Internal deadline `#lead` | `options.lead_time_days` 14 / 30 / 45 | 0–365 | Default 14. |
| 3 advanced | Show results rated `#minfit` | not sent | — | A results-page filter only; labelled so. |
| 4 | Access code (`#access-slot`) | header, as before | — | Unchanged access flow. |

Only the chosen mode's fields are sent. Entries typed in another mode stay in the form but are never submitted.

**Verified bodies** (captured by intercepting the request, deadline window set to 6 months):

| Mode | `input_type` | `input_text` | `profile` | `options` |
|---|---|---|---|---|
| researcher (example) | `pi_name` | "Dr. Sample Researcher (fictional)" | stage "Established investigator", 3 lanes, 2 rules | `{horizon_months: 6, lead_time_days: 14}` |
| project | `project` | the abstract | empty | same |
| topics | `keywords` | the keywords | empty | same |

Then one real harness run per mode reached "Your search is finished" with exactly one `POST /api/runs` each, although Find funding was clicked twice.

## 3. Edge-case matrix

| Case | Expected | Result | How verified |
|---|---|---|---|
| Continue with no type chosen | Error line with an icon above the options and in the bar, focus on the first option | Pass | `edge.js`, screenshot `match-type-error` |
| Continue with empty required fields | Error under each, focus first, "2 fields need attention." | Pass | screenshot `match-validation` |
| Abstract over 4,000 characters | Counter "4,010 of 4,000 characters, 10 over the limit" in the error colour; Continue blocked with the field error | Pass | `edge.js` |
| Areas over 40 lines or 300 characters a line | Field error with the engine's limit | Pass (logic), not screenshotted | code path shared with the abstract check |
| Switch type after typing | Other mode's entries kept, never sent | Pass | `edge.js` (researcher entries back after a project detour); payload test |
| Back (bar) | Previous step, values intact, focus on the question | Pass | `edge.js` |
| Browser Back / Forward | Moves between steps | Pass | `edge.js` |
| Edit from Review | Opens that step with values intact; "Return to review" goes straight back | Pass | `edge.js`, `g3.js` |
| Refresh mid-form | Same step, entries restored from this tab's draft | Pass | `edge.js` |
| Deep link `#review` with no draft | Opens step 1 | Pass | `edge.js` |
| Draft storage | `sessionStorage["signal.draft"]` only; nothing in localStorage | Pass | `edge.js` |
| Duplicate submit | One request | Pass | payload test (double click, one POST) |
| Network failure | "The search did not finish …", entries intact, focus on the message | Pass (after fix) | `edge.js`, flow `err-network` |
| 502 model unavailable | Engine message | Pass | state `match-error-502` |
| 503 daily cap / public cap / budget / source | Engine messages verbatim | Pass | flows `err-503-*` (budget and source are fixtures with the engine's wording) |
| 429 rate limit | Engine message | Pass | flow `err-429-rate` |
| 403 access code required | Access panel at the top of Review; Find funding disabled with the reason beside it | Pass | flow `err-403-access`, `guided-g2/` |
| Success | "Your search is finished", focus on Review the results | Pass | harness run per mode |
| Partial success (`model_failures > 0`), zero candidates, zero rated | Existing done-note wording | **Unverified** | the mock model cannot produce them; the wording is unchanged code |
| Leave with unsaved input | No prompt: the draft is kept in the tab | By design | owner decision (tab-only draft) |

## 4. Accessibility findings

| Finding | Status |
|---|---|
| Focus was lost to the page body after a failed search (the Find funding button hides while running) | Fixed: focus goes to the "Searching for funding" heading while running and to the error message after |
| Step changes move focus to the question heading (`tabindex=-1`), announced | Verified |
| Step list: `aria-current="step"`; completed steps are buttons with ", completed" | Verified in markup |
| Option rows are native radios in a fieldset with a legend; focus ring drawn on the row | Verified |
| Bar message is a polite live region; field errors use `aria-describedby` and `aria-invalid` | Verified |
| Sticky bar never covers a focused field (`scroll-padding-bottom`, `scroll-margin-bottom`) | Verified at 1440, 390, 320 and short viewports |
| axe (WCAG 2.0–2.2 A/AA) on the 12 guided states and the 16 flow states at 1440 (32 flows run, 1440 and 390) | 0 violations |
| Short viewports (390×420, 320×400: on-screen keyboard stand-in) and 200% zoom (640×450): focused fields and the first error stay clear of the bar; no overflow | Verified (`g4.js`) |
| The reason Find funding is disabled is in the bar and on the button (`aria-describedby`) | Verified |
| Real screen reader (VoiceOver/NVDA) pass | **Not done**: semantics checked in markup and axe only |

## 5. Modified files

| File | Change |
|---|---|
| `public/signal/match.html` | Rewritten as the guided shell. Field IDs kept except two: the career stage `<select id="stage">` and the deadline window `<select id="horizon">` became radio groups named `stage` and `horizon`, read by name in `app.js` (`pick()`). Three non-field IDs went with the old layout: `runactions`, `src-label` and `sys-status` (the status chip; its code checks the element exists). No other page or the backend referred to any of them. |
| `public/signal/app.js` | Step controller (show, validate, focus, hash, draft); run hook for the processing state; lanes message; "Find funding" copy |
| `public/signal/app.css` | Guided-shell block (tokens only) |
| `public/signal/results.html`, `calendar.html`, `review.html` | "Edit search" links to `match.html#review` |
| `docs/redesign/tools/ui-capture.js`, `ui-flows.js` | Walk the steps before Find funding; full-page shots lay the sticky bar out in flow |
| `DESIGN.md` | §8a Guided form |
| `DESIGN-REVIEW.md` | Guided implementation and passes G1–G4 |
| `docs/redesign/GUIDED-SEARCH.md` | This document |

Not touched: `backend/**`, `config.js`, `recorded-run.js`, deployment config, `.github/**`.

## 6. Limitations

- **No progress stages.** The engine answers in one request, so the processing view shows elapsed time only. Stages, percentages and time remaining would be invented.
- **No lookup.** A researcher's name is a label; the page does not suggest publications are read.
- **Project mode reads the abstract as written.** It does not extract key terms or characteristics; the brief's "objectives" and "methods" fields do not exist in the engine.
- **Funding sources are fixed** to Grants.gov; shown as a fact.
- **"Show results rated" is a display filter**, not a search criterion.
- **Partial-success and zero-result states** could not be produced on the mock harness (marked Unverified).
- **Reference screenshot** (GoFundMe) never arrived; proportions follow the written brief and GoFundMe's public CSS (about 34 / 66).
- **The "What happens when you search" rail is gone from Find funding.** One decision per step left no place for a six-step explainer; About carries it, and the review step says nothing is searched until Find funding. Bring a one-line link back if testers miss it.
- **Career stage default changed** from "Established investigator" to "Not stated", so nothing is assumed about a person. **Owner decision (2026-12-06): "Keep Not stated."**
- **No real screen-reader test.** Semantics were checked in the markup and with axe; a VoiceOver/NVDA pass is still to do.
- **Full-page screenshots** lay the sticky bar out in flow so nothing is hidden behind it; on screen it sticks to the bottom of the window.

## 7. Before and after

`docs/redesign/screenshots/loop/guided-compare/`: before (`guided-before/`, the long form) beside after (`guided-g4/`):

| File | Shows |
|---|---|
| `1440-researcher.png`, `390-researcher.png` | Researcher details |
| `1440-validation.png`, `390-validation.png` | Missing required fields |
| `1440-processing.png`, `390-processing.png` | Search running |
| `1440-after-steps.png` | Steps 1, 3 and 4 at 1440 |

Score: 79.9 before the guided search → 81.7 implemented → 82.3 (G1) → 82.7 (G2) → 83.3 (G3) → 83.7 (G4).
