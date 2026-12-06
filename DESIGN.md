# FORGE SIGNAL design specification

**Direction:** Modern intelligence. Institutional confidence.

This file governs every iteration of the refinement loop (`DESIGN-LOOP.md`). It is consolidated once and then kept stable. Learning goes to `DESIGN-REVIEW.md`, not here. It invents nothing: every rule below cites where it came from.

**Sources**

| Key | Source |
|---|---|
| BK | `docs/brand/BRAND_KIT.md` and `docs/brand/brand-kit.html` (branch `design/distinct`) |
| RD | `docs/redesign/REDESIGN.md` §§1–9b (redesign) and §9c (distinctiveness pass) |
| PRD | `docs/PRD_v0.2.md` §4 hard rules |
| OD | Owner decisions, December 2026, recorded in BK "Open questions" and the loop brief |
| CSS | `public/signal/app.css` `:root`, the implemented tokens |
| LB | The loop brief (adaptations to `DESIGN-LOOP.md`) |

`CLAUDE-PROMPT.md`, listed in `DESIGN-LOOP.md` §02, **does not exist** in this repository. It was not invented. The original implementation brief lives in RD §1 and in the redesign session's history.

---

## 1. What the product is

A research funding matcher. It reads Grants.gov announcements, narrows hundreds to a handful, rates research fit in words (High / Medium / Low) and keeps eligibility separate, and shows the sentence each rating rests on. A person reviews before any alert, and alerts are simulated. (PRD §1, §4)

The signature idea is **the funnel**: hundreds of announcements narrowed to a few you can defend. The logo is a funnel; the home page and the results counters show the recorded run's real narrowing (787 → 253 → 15 → 7), each set at one figure size so the four read as equals; the order and the rules carry the narrowing. (RD §9c; owner decision 2026-12-06 replaced the stepped sizes)

**Bold front, calm app.** Home, About and the full footer carry the brand expression. Find funding, Results, Deadlines and Review are quiet work surfaces with the same type and palette discipline. (OD, RD §9c)

References are the brief's product references only: Linear (left-aligned regular-weight display type), Ramp (live figures in tabular type), Attio (edge-to-edge tables, a rule-separated record panel), Elicit (evidence-first presentation). Principles only; nothing is copied. No imagery. (OD, RD §9c)

**About page** (owner decision 2026-12-06): the nav label "Methodology" became **About**. `about.html` covers what SIGNAL does, how a search works, the methodology (rating, evidence and eligibility, what people decide, limits), data and privacy, pilot status, and a Documentation list linking the technical documentation and, on GitHub (public repo `syaqubSMU/Forge`, branch `latest/main-2026-11-29`), the PRD, architecture, AI/people boundaries and source. "Methodology" stays as a footer link to `about.html#rating`.

## 2. Colour (BK §2, CSS)

No new colours without owner approval. (LB)

| Token | Hex | Role |
|---|---|---|
| `--ink` | `#18232D` | headings, strong text |
| `--text` | `#2E3A45` | body |
| `--text-2` | `#56616D` | secondary text |
| `--text-3` | `#68737D` | metadata, 13 px minimum |
| `--brand` Trust Blue | `#244B70` | the single action colour: buttons, links, focus, selection |
| `--brand-hover` / `--brand-press` | `#1B3A58` / `#152E46` | hover, pressed |
| `--brand-tint` / `-2` | `#EAF0F6` / `#D6E2EE` | selection only |
| `--coral` | `#E98262` | evidence rule and `mark` underline only; **never text** |
| `--canvas` / `--surface` / `--sunk` | `#F8F9FA` / `#FFFFFF` / `#F1F4F6` | page, panels, wells |
| `--line` / `--line-2` / `--line-3` | `#DDE2E7` / `#C5CDD5` / `#9DA9B5` | dividers / secondary outlines / brand-sheet sketches |
| `--border-control` | `#85919E` | input, select, textarea and segmented-control borders (3.05:1 on canvas) |
| `--success` / `--warning` / `--error` | `#1F6B4A` / `#7A5200` / `#A3261F` | with their `-bg` and `-line` tints |
| footer navy | `#20354B` | full and compact footer |

Rules:
- **Blue means action.** One action colour. A blue fill means primary or selected. (BK §2)
- **Coral marks evidence** found word for word in the announcement; the user's own entries get a grey rule. (BK §2)
- **Red means error.** No red except the logo dot and `--error`, which is always paired with a word and an icon. (OD Q2)
- **Status colour never works alone:** every state also has a word and a shape. (BK §2, §6)
- Background stays `#F8F9FA`. (OD)
- Sophistication is never bought with low contrast: text 4.5:1, large text and control boundaries 3:1. (DESIGN-LOOP §08, WCAG 2.2 AA)

## 3. Type (BK §3, RD §9c)

Sora (display, titles) and Inter (UI, body), self-hosted variable woff2, no external origins.

| Role | Spec |
|---|---|
| Display (home only) | Sora 400, `clamp(48px, 7vw, 96px)` / 0.98, −0.04em |
| Funnel figures (home) | Sora 400, one size `--fig` = `clamp(46px, 5.6vw, 84px)` / 0.9, tabular, one baseline. **Owner decision (2026-12-06):** the figures no longer step down in size; the narrowing reads from the order and the column rules |
| Page title h1 | Sora 400, 40 / 1.1, −0.025em (32 under 620 px); About `clamp(44px, 5.4vw, 76px)` |
| Section h2 | Sora 500, 24 / 1.25, −0.015em (21 under 620 px) |
| Sub-section | Inter 600, 16 / 1.35 |
| Body | Inter 400, 16 / 1.6 |
| Table text, controls | Inter 15, 400–500 |
| Metadata | Inter 13–14, 400 |

- **Size carries hierarchy, not weight.** Sora stays 400–500. (RD §9c)
- Nothing below 13 px. Sentence case everywhere; no all-caps labels, no tracked eyebrows. (BK §3)
- Tabular numerals for dates, counts, amounts, IDs. IDs in Inter, no monospace labels. (BK §3)
- Prose under 80 characters per line (72 on About, 68 for leads). (BK §3)

## 4. Space, shape, surfaces (BK §4, RD §9c)

- **Spacing scale** `--s1`…`--s12` = 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96 px. No arbitrary values where a token fits.
- **Radii:** `--r-1` 4 (tags, chips), `--r-2` 6 (inputs, buttons), `--r-3` 10 (alerts, floating panels). Pills 999 px only where the shape means something. No other radii.
- **Hairlines over boxes.** Tables, the pipeline, the detail panel, facts, next steps, the calculation, empty states and the confirmation are set with rules (a strong ink top rule and `--line` row hairlines), not bordered cards. Do not add a container when alignment and whitespace say the same thing. (RD §9c, DESIGN-LOOP §10)
- **Shadows** only where something floats (`--shadow-pop`: menus, the mobile detail view). No card shadows, no gradients, no glass. (BK §4)

## 5. Motion (BK §5)

100 / 160 / 220 ms tokens; everything 80–240 ms. Motion answers a user action; the only exception is the search spinner. No entrance animations. `prefers-reduced-motion` cuts all motion.

## 6. Icons and indicators (BK §6)

**Lucide only** (owner decision 2026-12-06): every icon comes from Lucide (lucide.dev, ISC licence) at its published geometry: 24 viewBox, 2 px stroke, `currentColor`, 14–18 px, `aria-hidden`; the control or the word beside it carries the meaning. Inline in markup and `app.js` (`ICON`, `icon()`); status glyphs (circle-alert, circle-check, circle-x, circle-help, arrow-right, code, bot, user, external-link) are the package's own files in `assets/icons/`, drawn as CSS masks so they take the text colour. No icon font, no emoji, no text glyphs (!, ✓, ×, →) standing in for icons.

**Illustrations** (owner decision 2026-12-06, replacing "no imagery" for this page): the About page uses four unDraw illustrations (`assets/illustrations/`), recoloured to the tokens only: `--brand` accent, `--ink`, `--line`, `--line-2`, `--sunk`, white; people are monochrome. Decorative (`alt=""`). No photographs of people, no padlocks or shields that suggest certifications. Credited on the page.

| Indicator | Treatment |
|---|---|
| Fit | three-bar meter in Trust Blue + the word High / Medium / Low. The rubric tier (Direct, Very strong, Strong, Conditional) appears only inside "How this fit was calculated", where it is explained (OD, B-19). **Never a percentage.** |
| Eligibility | circle glyph ✓ / ? / × + Eligible / **Needs verification** / Not eligible. Separate from fit. |
| Status | plain text; flags as outlined tags |
| Deadlines | filled dot = sponsor; outlined diamond = internal (sponsor − lead time, computed in code) |
| Evidence | coral rule = from the announcement; grey rule = from your entries |

## 7. Footer (BK §7, OD)

- Navy `#20354B`; headings white, secondary `#CFD9E2`, links `#8FB4E8` underlined, 2 px white focus ring.
- **Full variant** (Home, About, For reviewers, Admin): brand block + three ruled nav columns; then the sign-off: the shipped, unaltered stacked on-dark logo beside the tagline "Research intelligence. Connecting opportunities. Grounded in evidence." in Sora 400 (OD Q5); then the utility strip.
- **Compact variant** (Find funding, Results, Deadlines, Review): one brand line, then the utility strip.
- Utility strip keeps both lines, including "© 2026–2030 Shazia Yaqub." (OD)
- Logo files keep their names; the BK §1 mapping table is canonical (OD Q4). Logo SVGs are never altered. Logo direction (BK Q6, sketches A/B) is **open** and is not decided by the loop.

## 7a. Guided form (Find funding)

Find funding is a guided form: one decision per step, four steps (Search type, Research details, Search criteria, Review). It is the only guided surface; every other page keeps its working layout. (Owner brief "Guided Funding Search", December 2026)

| Element | Rule |
|---|---|
| Shell | ≥1024 px: two columns, 34 / 66. Left guidance on `--canvas` with a 1px `--line` rule, sticky under the header; right form on `--surface`, content max 600 px centred. Under 1024 px: one column (count, question, guidance, form, bar); the step list and coverage note are hidden, the count "Step N of 4" stands in. |
| Header | Logo, About, "Leave search" (to Home). No status chip. The compact footer stays. |
| Step list | Ordered list. Done: tinted circle with a check, the label a link-style button back to that step (screen readers hear ", completed"). Current: ink circle, `aria-current="step"`. Upcoming: outlined, plain text. Never a percentage. |
| Question | Sora 400, `clamp(32px, 2.8vw, 42px)`, max 15ch, the focus target after every step change (`tabindex="-1"`). One or two lines of guidance in `--text-2` below. |
| Option row | Full-width label: icon (24 px, `--text-2`), title Inter 500 17 px, one line of description, the native radio at the right. Border `--line-2`, radius `--r-2`. Hover: `--canvas`, `--border-control`. Selected: `--brand-tint`, `--brand` border, brand icon, filled radio. Focus ring on the row. A compact variant (no icon) for career stage and deadline window. No auto-advance. |
| Action bar | Sticky at the bottom of the form column: white, 1px `--line` top rule. Back (secondary) left, absent on step 1; Continue right; on Review the primary reads "Find funding". The message between them is a polite live region ("2 fields need attention."). Inputs have `scroll-margin-bottom: 120px` so the bar never covers a focused field or its error. |
| Validation | On Continue only, plus the existing blur check on required fields. Errors sit under the field with the error icon and the word, the first invalid field gets focus, the bar says how many. Limits are the engine's (4,000 characters; 40 lines × 300; 20 × 600); the abstract has a live counter. |
| Advanced criteria | A disclosure on step 3. Its summary says "defaults in use" or "N changed from the defaults" (ink, 500), and the changed values appear on Review. |
| Review | Hairline groups (ink top rule, `--line` between) with an Edit button each; then the access panel, the verbatim privacy notice and the run notes. |
| Processing | While the search runs the steps, bar and step list hide (`data-run`); the question reads "Searching for funding", the guidance repeats what was searched, and the existing honest progress view (elapsed time, Stop waiting) shows. No stages, percentages or time remaining. |
| Draft | The form as typed is kept in `sessionStorage["signal.draft"]` for this tab only (OD). Nothing in localStorage. |
| URL | Each step sets `#type`, `#details`, `#criteria` or `#review`; browser Back and Forward move between steps; a deep link opens only a step whose earlier steps are complete. |
| Colour | No coral (evidence only), no new colours. |

## 8. Voice and required wording (BK §8, PRD §4)

Plain, specific and calm. Active verbs; buttons say what happens. Errors say what happened and what to do next, never apologise, never blame. Never claim a fit percentage, accuracy, speed, learning, or invented data; Grants.gov is the only searchable source today.

Verbatim, never edited:
- "FORGE SIGNAL · capstone project, SMU Cox MS in AI in Business. Not an approved or endorsed university service, and not a replacement for university systems."
- "Needs verification"
- "No explicit support found in the provided sources."
- "DRAFT. Review and edit before sending." and the "[DRAFT]" subject prefix
- "Review and confirm simulated alert"
- "Alert recorded. No email was sent."
- The engine's own limit, access and budget messages.

## 9. Hard constraints (LB, PRD §4)

- No changes to `backend/**`, `config.js`, `recorded-run.js` (sha256 `0b8cac43…ddceea`), the API, deployment config or `.github/**`.
- No element-ID or API contract changes that `app.js` or the backend depend on, without owner approval.
- No inline `style` or `script`; no external origins (CSP).
- No real email; no paid or live AI searches; no secrets or private data.
- Never display fit percentages. Never invent a deadline, eligibility requirement, amount, quote or source.
- Settings stays hidden as "Admin preview (not connected)". (OD)
- Git: local only. No push, no merge, no branch deletion, no history rewrite; undo with `git revert`.

## 10. Conflicts and how they are resolved

| # | Conflict | Resolution |
|---|---|---|
| C1 | BK §4 says borders "`--line-2` around inputs". OD Q3 introduced `--border-control`, and BK §2 uses it. | `--border-control` wins (owner decision; accessibility 3:1). BK §4 wording is stale. |
| C2 | BK §4 lists `--r-3` "panels, tables, cards"; RD §9c removed boxes from tables, panels and cards. | RD §9c wins for those components (later, owner-directed). `--r-3` stays for alerts and floating surfaces. |
| C3 | BK §7 table says the footer logo is 140 px; the sign-off logo is up to 440 px. | Both hold: 140 px in the brand block, up to 440 px in the sign-off. |
| C4 | DESIGN-LOOP §02 asks for `CLAUDE-PROMPT.md`. | Missing; not invented (see top). |
| C5 | DESIGN-LOOP §07 flags "middle-dot meta strings" style patterns; the disclaimer and utility strip contain "·". | Required/owner wording wins; those strings stay verbatim. |
| C6 | DESIGN-LOOP §16 "revisit references" vs the portfolio cosmos references the owner set aside. | Only Linear, Ramp, Attio, Elicit (OD). |
