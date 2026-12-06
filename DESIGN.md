# FORGE SIGNAL design specification

**Direction:** Modern intelligence. Institutional confidence.
**Status:** Standard v2, 6 December 2026. It replaces the loop-era spec (git history keeps that version). It changes only when the owner decides something, and each decision is logged by D-number.
**Basis:** the trust study (`docs/research/TRUST-STUDY.md`) and owner decisions D-8 to D-23. Tokens are the ones in `public/signal/app.css :root`. If a value here and in the CSS ever differ, fix the code to match this file.

Each rule uses one of four words:
- **must:** a hard requirement;
- **should:** the default; any departure needs a reason in `DESIGN-REVIEW.md`;
- **may:** allowed;
- **never:** prohibited.

---

## 0. Trust principles

These come from the study of 10 finance and funding platforms. They are ranked, and they override visual preference.

1. **Show provenance at the point of decision.** Every figure, rating and quote must show where it came from and when it was retrieved, next to the item itself, not on another page.
2. **Say what it is not.** The scope line ("Federal opportunities from Grants.gov. State and foundation sources are not yet searchable.") and the capstone disclaimer must stay visible wherever a search starts or results appear.
3. **Be exact, or say "Not stated".** Use units, identifiers and dates. Never round when the exact value is known. Never fill in a missing value.
4. **Put each caveat next to its claim.** Use one caveat pattern (§9.5). Never stack general warnings away from the thing they qualify.
5. **Link the method.** Each claim the product makes must link to the part of the About page (Methodology sections) that explains it.
6. **Name the known gaps.** About › Limits is a trust feature. Keep it current and reachable from every page.
7. **Keep figures consistent.** Every count shown comes from one source (`recorded-run.js` or the run response), so figures never drift between pages.
8. **Use restraint as credibility.** Institutional tools earn trust by being calm. Scale, colour and motion should serve reading, not persuasion.
9. **Never borrow credibility.** No logos, testimonials, badges, user counts, accuracy figures or "trusted by" lines (§15).

## 1. Product and audience

FORGE SIGNAL is a screening aid for research development staff and reviewers. It reads Grants.gov announcements and narrows hundreds of them down to a short list. It rates research fit in words (High / Medium / Low), keeps eligibility separate, and quotes the sentence each rating rests on. A person decides everything, and alerts are simulated.

It is a capstone project, not a university service.

The signature idea is **the funnel**: the recorded run's real narrowing, 787 → 253 → 15 → 7, set as four equal figures (D-18).

**Register (D-19):** calm and institutional on every page. Home and About may have a larger title, but nothing on any page is set at marketing scale.

### 1a. Surfaces: marketing site and product (6 Dec 2026)

One codebase and the same URLs, two shells. The `data-shell` attribute on `.site-header` says which.

| Surface | Job | Pages | Header | Footer |
|---|---|---|---|---|
| Marketing site (`data-shell="marketing"`) | Persuade and read | `index.html` Home, `how-it-works.html` How it works, `about.html` About, `technical.html` For reviewers | Logo → Home; nav: How it works, About, For reviewers; one primary button "Open SIGNAL" → `match.html`. No source stamp. | Full |
| Product (`data-shell="product"`) | Operate | `match.html` Find funding, `results.html` Results, `calendar.html` Deadlines, `review.html` Alert review | Logo → Home; nav: Find funding, plus Results once a run exists (`data-run-link`); the source stamp (§9.1); a quiet "About SIGNAL" text link back to the site (hidden ≤ 520 px, where the compact footer carries About) | Compact |

- The Results area keeps its `.runnav` tabs (Opportunities, Deadlines, Alert review). Find funding keeps its guided header with "Leave search" (§8a) and adds only the product shell marker.
- How it works holds the method (`#how`, `#rating`, `#trust`, `#people`). About holds `#what`, `#limits`, `#data`, `#built`, `#docs`. Old `about.html#how|rating|trust|people` links are sent to `how-it-works.html` with the same anchor by `app.js`.
- Header controls are at least 44 px tall under 760 px. No new tokens: both shells use the existing header, button and link styles.

## 2. Brand and logo

- **Logo files:** the logo SVGs in `public/signal/assets/` must never be altered. Their names stay as they are; the brand kit's mapping table is canonical (D-12). The logo direction (brand kit Q6) is open and decided only by the owner.
- **Header logo:** 28–32 px tall.
- **Footer logos:**
  - brand block: 140 px wide;
  - sign-off: at most 200 px wide (D-19).
- **Tagline** (full footer only): "Research intelligence. Connecting opportunities. Grounded in evidence." Sora 400, 26 px (22 px on phones), inside D-19's 24–28 px range. Never edited.
- **Imagery (owner request, b17985a):** illustrations only, no photos. The four unDraw illustrations on About are recoloured to tokens, with monochrome people and a visible credit line. Never use padlocks, shields or other security imagery, never show people as customers, and never imply partners. Home and the work surfaces carry no imagery.

## 3. Colour

There are no new colours without an owner decision. Components use semantic tokens only; raw hex values never appear outside `:root`.

| Token | Hex | Role | Contrast |
|---|---|---|---|
| `--ink` | #18232D | headings, strong text | 15.9:1 on white |
| `--text` | #2E3A45 | body | 11.6:1 on white |
| `--text-2` | #56616D | secondary text | 6.3:1 on white, 6.0:1 on canvas |
| `--text-3` | alias of `--text-2` (#56616D) | kept as a name only; three text levels: ink, body, secondary (D-24) | 6.3:1 on white, 6.0:1 on canvas |
| `--brand` (Trust Blue) | #244B70 | the only action colour: buttons, links, focus, selection | 9.0:1 on white |
| `--brand-hover` / `--brand-press` | #1B3A58 / #152E46 | hover, pressed | |
| `--brand-tint` / `--brand-tint-2` | #EAF0F6 / #D6E2EE | selection only | |
| `--coral` | #E98262 | evidence rule and `mark` underline only; **never text** | |
| `--canvas` / `--surface` / `--sunk` | #F8F9FA / #FFFFFF / #F1F4F6 | page / panels / wells | |
| `--line` / `--line-2` / `--line-3` | #E5E9ED / #C5CDD5 / #9DA9B5 | dividers (lighter since D-24: "structure felt, not seen") / secondary outlines / brand-sheet sketches | 1.22:1 / 1.61:1 / 2.39:1 on white; dividers are not control edges, which use `--border-control` at 3.21:1 |
| `--border-control` | #85919E | form-control borders (D-11) | 3.2:1 on white, 3.05:1 on canvas |
| `--success`, `--warning`, `--error` | #1F6B4A, #7A5200, #A3261F | each with its `-bg` and `-line` tints; always paired with a word and an icon | ≥ 4.5:1 on its own bg |
| Footer navy | #20354B | footer background (D-9); text #FFFFFF, secondary #CFD9E2, links #8FB4E8 | |

**Rules:**
- Blue means action.
- Coral means evidence found word for word in the announcement.
- Red means error, with the logo dot as the only exception (D-10).
- Colour never carries meaning alone.
- Text must reach 4.5:1. Large text and control boundaries must reach 3:1.
- **No status dots.** A coloured dot is never used as a health or status signal (D-20).

## 4. Type: one standard scale

Fonts are Sora (titles) and Inter (everything else), as self-hosted variable woff2 files. There are no external font origins.

| Role | Desktop | Mobile (<620 px) | Weight | Line height | Tracking | Use |
|---|---|---|---|---|---|---|
| Display | 56 px at ≥ 1024 px (inside D-19, beside the hero frame); `clamp(40px, 4vw, 60px)` from 620 to 1023 px | 40 | Sora 400 | 1.02 | −0.03em | Home h1 only (D-19, D-24) |
| Figure | `clamp(40px, 3.8vw, 56px)` | 40 | Sora 400, tabular | 0.95 | −0.02em | The four funnel figures. All four are one size and share one baseline (D-18, D-19). |
| Page title | 40 | 32 | Sora 400 | 1.1 | −0.025em | Every other h1, About included |
| Question | `clamp(32px, 2.8vw, 42px)` | 30 | Sora 400 | 1.12 | −0.02em | Guided-form step question |
| Section | 28 | 22 | Sora 400 | 1.2 | −0.015em | Home section headings |
| Sub-head | 24 | 21 | Sora 500 | 1.25 | −0.015em | h2 inside pages |
| Panel title | 20 | 20 | Sora 500 | 1.25 | −0.01em | Detail panel title |
| Tagline | 26 | 22 | Sora 400 | 1.2 | −0.01em | Footer sign-off only |
| Label head | 16 | 16 | Inter 600 | 1.35 | 0 | h3, group labels |
| Body | 16 | 16 | Inter 400 | 1.6 | 0 | Prose |
| Table and controls | 15 | 16 | Inter 400–500 | 1.45 | 0 | Rows, inputs, buttons |
| Metadata | 13–14 | 13–14 | Inter 400 | 1.5 | 0 | Provenance, captions, IDs |

**Rules:**
- Size carries the hierarchy, not weight; Sora stays at 400–500.
- Text is never smaller than 13 px.
- Use sentence case. No all-caps labels and no tracked eyebrow labels.
- Dates, counts, amounts and IDs use tabular numerals. Never use monospace for labels.
- Keep line length: prose ≤ 72ch, leads ≤ 68ch, table cells wrap.
- There is one h1 per page, and heading levels are never skipped.

## 5. Space, grid, breakpoints

- **Spacing tokens:** `--s1`–`--s12` = 4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96 px. Use a token wherever one fits.
- **Container:** max 1200 px for content and 1440 px for work surfaces (Results, Deadlines), with 24 px gutters (16 px under 620 px).
- **Breakpoints:** six: 520, 620, 760, 960, 1024 and 1280 px. Check layouts at 320, 390, 768, 1024, 1280, 1440 and 1920.
- **Sections:**
  - Home sections are separated by 64–96 px.
  - Work surfaces use 24–40 px between blocks.
  - A heading sits closer to its content than to the block above it.
- **No horizontal scroll** at any width. A wide table must show the "Scroll sideways to see the whole table." hint (B-18).

## 6. Surfaces, borders, radii, elevation

- **Hairlines over boxes.** One exception (D-24): the Home hero frame around the recorded result, set off by `--shadow-frame` with no border. Tables, the detail panel, facts, steps and empty states are set with rules: a 1px ink top rule and `--line` between rows. Never wrap something in a box when alignment already groups it.
- **Radii:** 4 px for tags, 6 px for inputs and buttons, 10 px for alerts and floating surfaces. Pills only where the shape carries meaning.
- **Elevation:** `--shadow-frame` (an ink-derived 1 px ring plus a soft long shadow, D-24) is the only shadow on a resting surface, used only for the Home hero frame. `--shadow-pop` stays for things that float over the page: menus and the mobile detail view. No card shadows, gradients, glass or blur.
- **Z-order:**
  - content: 0
  - sticky header and bars: 10
  - detail panel (mobile): 20
  - popover: 40
  - skip link: 100

## 7. Icons and indicators

Icons are **Lucide only** (owner request, b17985a): the package's SVG files in `assets/icons/` (ISC licence copied there), drawn as CSS masks in `currentColor`, or exact inline copies of Lucide geometry (`app.js` `ICON`, the Find funding option icons), 16–18 px, `aria-hidden`. No other icon source. The visible word carries the meaning. No emoji and no icon font.

| Indicator | Treatment | Never |
|---|---|---|
| Fit | Three-bar meter in Trust Blue plus High / Medium / Low. The rubric tier appears only in "How this fit was calculated" (D-15). | A percentage, a score or a probability |
| Eligibility | Lucide circle-check / circle-help / circle-x plus Eligible / **Needs verification** / Not eligible. Kept separate from fit. | Merged with fit, or guessed |
| Status | Plain text using the source's own words (Posted, Forecasted, Closed, Archived) | Coloured pills |
| Deadlines | Filled dot for the sponsor deadline; outlined diamond for the internal one (computed in code) | An estimated date |
| Evidence | Coral rule for text from the announcement; grey rule for the user's own entries | Coral used as decoration |
| Source | A plain text stamp (§9.1) | A green "live" dot (D-20) |

## 8. Components and their states

Every interactive component must define all of these states: **default, hover, focus-visible, active, disabled, loading, error**. Focus is a 2 px `--focus` outline with a 2 px offset (white on navy). Touch targets are at least 44 × 44 px under 760 px and at least 24 px everywhere.

| Component | Rules |
|---|---|
| Primary button | Brand fill, white text, 6 px radius, 44 px tall. One per view. Its label names the result ("Find funding"). When loading it is disabled, with `aria-busy` and an unchanged label width. |
| Secondary button | White, `--border-control` border, ink text. |
| Text link | Brand colour, underlined, 1 px offset 3 px. Visited links look the same. |
| Input, select, textarea | Visible label above the field, helper text below it, `--border-control` border, 44 px tall. The error sits under the field with the icon and the word, and the field gets `aria-invalid` and `aria-describedby`. Never rely on a placeholder as the label. |
| Option row (guided form) | As in §8a: icon, title, one line of description, a native radio. The selected state uses tint, a brand border and the filled radio. |
| Step indicator | An `ol` with done, current (`aria-current="step"`) and upcoming states. Never a percentage. |
| Action bar | Sticky at the foot of the form column, with a 1 px top rule. Back on the left, the primary on the right, and a polite live message between them. |
| Table | 1 px ink top rule, `--line` rows, a sortable column header that shows its direction. The first column is the title with sponsor · ID under it. An empty value reads "Not stated". |
| Detail panel | Opens on click (iteration 7, owner choice). Rule-separated, sticky at viewport height (T-9, partly met: a long "Why it matches" still pushes the first quote below the panel's edge, so the panel scrolls). Order: title, sponsor and ID, official link, fit and eligibility, why it matches, evidence, how the fit was calculated, deadlines, next step. |
| Toolbar | Search, then Filter (a disclosure showing "(N on)"), then the count (`aria-live`), then sort. |
| Notice | One line with an icon and a word: info or warning (circle-help), error (circle-alert). Use a tinted box only for an error that blocks the task. |
| Disclosure | A native `details`/`summary`. The summary states what is inside and its count. |
| Footer, full | Navy. Brand block plus three nav columns, then the sign-off (logo ≤ 200 px, tagline 24–28 px), then the utility strip. |
| Footer, compact | One brand line plus the utility strip. |
| Utility strip | Left: "FORGE SIGNAL · Federal funding · Pilot release" (D-22). Right: "© 2026–2030 Shazia Yaqub." verbatim (D-13). |

### 8a. Guided form (Find funding)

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
| Review | Hairline groups (ink top rule, `--line` between) with an Edit button each; then the access panel and one "Before you search" list (§9.5): the verbatim privacy notice, the public-information note, the recorded-example offer and the run note. |
| Processing | While the search runs the steps, bar and step list hide (`data-run`); the question reads "Searching for funding", the guidance repeats what was searched, and the existing honest progress view (elapsed time, Stop waiting) shows. No stages, percentages or time remaining. |
| Draft | The form as typed is kept in `sessionStorage["signal.draft"]` for this tab only (OD). Nothing in localStorage. |
| URL | Each step sets `#type`, `#details`, `#criteria` or `#review`; browser Back and Forward move between steps; a deep link opens only a step whose earlier steps are complete. |
| Colour | No coral (evidence only), no new colours. |

## 9. Trust patterns

### 9.1 Source stamp (header)
- **Live mode:** "Source: Grants.gov (federal)" as plain metadata text. No dot and no "Live" (D-20). Product header only (§1a).
- **Recorded mode:** "Recorded example". The recorded banner states the date and that the researcher is fictional.

### 9.2 Provenance line (next to data)
It sits directly under the h1 on Results and Deadlines, in metadata size, and uses the existing `provenance()` text:

> Source: Grants.gov public API. Read from a stored copy retrieved {date, time} ({n} records). Confirm every date on the sponsor page.

The date always comes from the run data. It is never hard-coded and never estimated.

### 9.3 Freshness on records
Each quote ends: "Found word for word in the source, retrieved {date}." Each result row links to the official announcement.

### 9.4 Method links
Every product claim links to its anchor on the About page:
- the "What you can rely on" items;
- the fit word, through "How this fit was calculated";
- the eligibility note;
- the excluded group.

About shows "Last reviewed {date}" under its h1. The date is updated by hand whenever that page's content changes. The rubric version is shown only where run data supplies it.

### 9.5 Caveat pattern
A caveat is one sentence placed directly after the claim it qualifies, with the "?" or warning icon only when the person must act. Before a search starts, the notes are a single list titled "Before you search", all in one style. The privacy wording stays verbatim.

### 9.6 Error pattern
Every error answers four questions, in this order:
1. What happened (the engine's verbatim message).
2. What it means for this search.
3. What to do next (one action).
4. Whether the person's entries are kept.

Errors never apologise, never blame the person, and never give contradictory advice.

### 9.7 Recorded vs live
Recorded content always carries its date, "fictional researcher", and a way out ("Leave the example"). It is never called a live search.

### 9.8 Accountability
- The capstone disclaimer appears in every footer, verbatim.
- About › Pilot status names the owner and the course.
- About › Limits ends with one sentence (D-21): the sponsor's announcement is the authority, so check it before acting; reviewers reach the project owner through the ITOM 6216 course.
- No email address is published.

## 10. Content and voice

Plain, specific and calm, with active verbs. A button says what happens when it's pressed. No exclamation marks, no superlatives (best, largest, most), and no unsupported adjectives (powerful, smart, seamless).

**Never edited, always verbatim:**
- "FORGE SIGNAL · capstone project, SMU Cox MS in AI in Business. Not an approved or endorsed university service, and not a replacement for university systems."
- "Needs verification"
- "No explicit support found in the provided sources."
- "DRAFT. Review and edit before sending." and the "[DRAFT]" subject prefix
- "Review and confirm simulated alert"
- "Alert recorded. No email was sent."
- "© 2026–2030 Shazia Yaqub."
- The footer tagline
- The engine's own limit, access, budget and error messages

## 11. Accessibility checklist (WCAG 2.2 AA)

- [ ] Contrast: text ≥ 4.5:1, large text and control boundaries ≥ 3:1 (§3).
- [ ] Focus is visible on every interactive element; nothing is hidden behind sticky bars (`scroll-margin`).
- [ ] Keyboard: tab order follows the visual order; the detail panel opens with Enter and closes with Esc, returning focus to the row; disclosures use `aria-expanded`.
- [ ] Semantics: one h1, no skipped heading levels, landmarks, `fieldset`/`legend` for groups, `aria-current` for steps and nav.
- [ ] Live regions: result count, form status and errors.
- [ ] Targets: ≥ 24 px everywhere and ≥ 44 px under 760 px.
- [ ] Reflow at 320 px and 200% zoom with no horizontal scroll.
- [ ] `prefers-reduced-motion` removes all motion.
- [ ] axe: 0 violations across all captured states.

## 12. Motion

Durations are 100, 160 and 220 ms. Motion only answers a user action; the search spinner is the only exception. No entrance animations, parallax or animated numbers. Animate `transform` and `opacity` only.

## 13. Responsive rules

- At ≥ 1280 px, Results shows the table at full width, and the detail panel opens beside it on click.
- Under 1024 px, everything becomes one column. The guided form shows "Step N of 4".
- Under 760 px:
  - the detail panel opens as a full-screen view;
  - filters sit behind the Filter disclosure;
  - targets are 44 px.
- The footer's nav columns stack under 760 px, and the sign-off stacks with the logo above the tagline.

## 14. Hard constraints

- No changes to `backend/**` code, `config.js`, `recorded-run.js` (sha256 `0b8cac43…`), the API, deployment config or `.github/**` (comments in `deploy.yml` excepted).
- No element-ID or API contract changes without owner approval.
- No inline `style` or `script`; no external origins (CSP).
- No real email, no paid or live AI searches, no secrets or private data.
- Never show a fit percentage. Never invent a deadline, eligibility rule, amount, quote, source or count.
- Git: work on local branches; the project overview pushes, with the noreply author (D-17). **D-23 (6 Dec 2026) overrides the old "never `main`" rule here and in `DESIGN-LOOP.md` §22:** the redesign was merged into `main` (PR #14), which is now the release line for the pages. Merging into `main` still needs the owner's approval.

## 15. Do and don't

| Do | Don't |
|---|---|
| Date every figure and quote | Show an undated "live" indicator |
| Say "Not stated" | Estimate or round a missing value |
| Link each claim to its method | Assert quality ("accurate", "smart") |
| Put a caveat next to its claim | Stack general warnings |
| Use one primary action per view | Repeat calls to action |
| Use rules and whitespace | Use cards, shadows or gradients (one exception: the Home product frame, D-24) |
| Name the limits | Hide gaps or bury the method |

**Never fake:** institution or partner logos, testimonials, user or search counts, "trusted by" lines, security or compliance badges (SOC 2, ISO and the like), awards, accuracy or speed figures, invented contacts, or live data shown as current when it is a stored copy.

## 16. Pre-delivery checklist

- [ ] Every number on screen traces back to the run data or `recorded-run.js`.
- [ ] Every page that shows results has its provenance line, with the date taken from the data.
- [ ] No status dots and no "Live" wording (D-20).
- [ ] Type sizes match the scale in §4; nothing is larger than Display.
- [ ] No new colour, and no raw hex outside `:root`.
- [ ] Required wording counts are unchanged (the disclaimer appears on all 8 pages).
- [ ] `checks.sh`: pytest 304 passed / 5 skipped, sha unchanged, guard diff empty, CSP clean.
- [ ] axe shows 0 violations; overflow, clip, focus and touch scripts are clean at all widths.
- [ ] Screenshots are captured and inspected at 320, 390, 768, 1024, 1280, 1440 and 1920.

## Decision index

Commit IDs in this file are the local `design/loop` hashes; their copies on GitHub's `main` have other IDs, mapped in `docs/redesign/FINAL-REPORT.md`.

| ID | Decision |
|---|---|
| D-8 | The redesign is done in its own copy of the repository |
| D-9 | Navy footer |
| D-10 | Red only for errors (and the logo dot) |
| D-11 | `--border-control` for form-control borders |
| D-12 | Logo file names kept, with a mapping table |
| D-13 | "© 2026–2030 Shazia Yaqub." is kept |
| D-14 | The design loop was approved |
| D-15 | Fit shown as a word; the rubric tier appears only in the calculation |
| D-16 | Career stage defaults to "Not stated" |
| D-17 | Push only to `signal-redesign/design-loop`, with the noreply author |
| D-18 | The funnel figures share one size |
| D-19 | Calm, institutional scale: Display ≤ 64 px, Figure ≤ 56 px, footer logo ≤ 200 px, tagline 24–28 px (set at 26) |
| D-20 | Source stamp instead of the "Live" dot chip |
| D-21 | No published contact; authority and course-route sentence instead |
| D-22 | No © on the left utility-strip line |
| About page | Nav "Methodology" becomes "About"; documentation links to the public repository; unDraw illustrations; Lucide-only icons (owner request, b17985a) |
| 1,376 vs 787 | The Results provenance line explains the stored copy (posted and forecasted) against what a search reads (posted only) (owner decision, eae6663) |
| Two shells | Marketing site (Home, How it works, About, For reviewers) and product (Find funding, Results, Deadlines, Alert review) on the same URLs; How it works split out of About (§1a; overview request, 6 Dec 2026) |
| D-24 | Polish from the reference study (`docs/research/REFERENCE-STUDY.md`): product-first Home hero (the real recorded result framed beside the headline), lighter dividers (`--line` #E5E9ED), three text levels (`--text-3` aliased to `--text-2`), `--shadow-frame` (the only shadow on a resting surface); hero h1 floor 56 px at ≥ 1024. Cool neutrals kept (owner: "Yes, apply all", 6 Dec 2026) |
| D-23 | The redesign is merged into `main` (PR #14, merge 861bb40, 6 Dec 2026) and is live at `/` and `/latest/`. Overrides §14's "never `main`" rule and `DESIGN-LOOP.md` §22 |
