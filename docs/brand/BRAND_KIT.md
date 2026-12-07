# FORGE SIGNAL brand kit

> **Governing palette again (7 Dec 2026).** On the owner's decision the interface is back on this kit's Trust Blue + coral system: Trust Blue `#244B70` for action, coral `#E98262` for evidence marks only, cool neutrals, Sora headings and Inter body text. Later on 7 Dec the owner asked for a visibly cool background: the page is now `#F2F5F9` (sunk `#E9EEF4`, sunk-2 and hairline `#DDE4EC`, firm `#C3CDD8`, strong `#9AA7B5`, control border `#7A8696` at 3.4:1 on the page and 3.7:1 on white). Later still (7 Dec), the owner chose a colour play of dark blue, light blue and coral for the home hero: logo navy headline, a sky wash (`#DCEBF8` to `#A9CDEE`, no circles), faint signal-line arcs, and one coral Find funding button with ink text (5.95:1, hover `#F09A7E`). Coral is otherwise evidence only. Type stays restrained (nothing larger than 38 px; page titles in ink). No green, brown or amber anywhere: positive status is Trust Blue, "check this" and evidence text are coral-ink `#B23B2A`, errors red. The neutral tables further down predate this and keep their older values for the record. `public/signal/app.css` `:root`, `DESIGN.md` and `public/signal/README.md` carry the same values. One deliberate difference: the footer stays light (white with a hairline), so the standard logo is used there instead of the on-dark version.

This kit describes the brand as the interface uses it on `main` (the redesign, merged 6 Dec 2026, D-23); `DESIGN.md` is the governing spec. The logo files and their rules come from `logo-final/LOGO_USAGE.md` and are unchanged. Every colour, size and ratio below is taken from `public/signal/app.css`. Where the kit and the owner's rules still disagree, the item is listed under [Open questions](#open-questions-for-the-owner) and not decided here.

Visual sheet: [`brand-kit.html`](brand-kit.html). It shows the logo versions, construction and clear space, colour, type, indicators and scales, built on the real `app.css` and self-hosted fonts. Open it from disk; it uses no external origins. Its small monospace annotations belong to the sheet only; the interface never uses a monospace face for labels.

Tagline: **Research intelligence. Connecting opportunities. Grounded in evidence.**
It appears in the full footer, beside the large stacked logo (section 7).

---

## 1. Logo

FORGE is the parent name. SIGNAL is its first tool. The artwork must not be redrawn, re-spaced or recoloured.

### Canonical files

The app ships byte-identical copies of the `logo-final` artwork under shorter names. Checked by SHA-256. This table is the canonical reference between the two sets; the files keep their current names in both places (owner decision, open question 4).

| Canonical file (`docs/brand/logo-final/`) | Shipped as (`public/signal/assets/`) | Use |
|---|---|---|
| `forge-signal-logo-main.svg` | `forge-signal-logo.svg` | header, footer, documents |
| `forge-signal-logo-main-on-dark.svg` | `forge-signal-logo-on-dark.svg` | navy or dark backgrounds |
| `forge-signal-logo-showcase.svg` | `forge-signal-logo-stacked.svg` | large format, title slides |
| `forge-signal-logo-showcase-on-dark.svg` | `forge-signal-logo-stacked-on-dark.svg` | large format on dark |
| `forge-signal-icon.svg` | `forge-signal-icon.svg` | favicon, app tile, 16–32 px |
| `-navy-1colour`, `-white-1colour`, `forge-signal-icon-red-tile.svg` | not shipped | photos, busy backgrounds, avatars |

### Logo colours

These are fixed and belong to the logo only:

| Part | Hex |
|---|---|
| FORGE | `#213159` navy |
| SIGNAL | `#3D6098` blue (`#8FB4E8` on dark) |
| Dot | `#F04B4C` red |

No red anywhere except the logo dot and the error state (`--error #A3261F`, always paired with a word and an icon).

### Clear space and size

- **Clear space:** at least the height of the funnel's top arc (about one third of the logo's height) on every side.
- **Minimum widths:**
  - main logo: 140 px
  - showcase: 200 px
  - full icon: 32 px; below that use `forge-signal-icon.svg`, which has two arcs and a bolder dot

### Misuse

- Redrawing letters or arcs, or changing their spacing.
- Recolouring the dot or adding any other red. The only other red is `--error`, as set out in section 2.
- Placing the main logo where navy or white loses contrast.
- Using the logo next to SMU marks. FORGE SIGNAL is not an approved or endorsed university service.

---

## 2. Colour

The interface has its own palette, separate from the logo. Trust Blue is the single action colour. Coral is an accent and never carries text.

Contrast ratios below were measured with the WCAG 2 formula. The surfaces are white `#FFFFFF`, canvas `#F8F9FA` and sunk `#F1F4F6`.

| Token | Hex | On white | On canvas | Role |
|---|---|---|---|---|
| `--ink` | `#18232D` | 15.94 | 15.13 | headings, strong text |
| `--text` | `#2E3A45` | 11.62 | 11.02 | body |
| `--text-2` | `#56616D` | 6.31 | 5.99 | secondary text, hints |
| `--text-3` | alias of `--text-2` `#56616D` | 6.31 | 5.99 | name kept for older rules; since D-24 there are three text levels (ink, body, secondary) |
| `--brand` Trust Blue | `#244B70` | 9.07 | 8.60 | buttons, links, focus, selection; white on it 9.07 |
| `--brand-hover` / `--brand-press` | `#1B3A58` / `#152E46` | 11.71 / – | | hover and pressed |
| `--brand-tint` / `--brand-tint-2` | `#EAF0F6` / `#D6E2EE` | | | selected row, AI step, chips; ink on tint 13.89 |
| `--coral` | `#E98262` | 2.68 | 2.54 | accent only: the rule beside a verified quote and `mark` underlines. **Never text** |
| `--coral-ink` / `--coral-tint` | `#9A4A22` / `#FCEFEA` | 6.22 | | reserved for coral-tinted labels |
| `--canvas` / `--surface` / `--sunk` | `#F8F9FA` / `#FFFFFF` / `#F1F4F6` | | | page, panels, wells |
| `--line` / `--line-2` / `--line-3` | `#E5E9ED` (D-24; was `#DDE2E7`) / `#C5CDD5` / `#9DA9B5` | 1.22 / 1.61 / 2.39 | | panel and table dividers / secondary buttons, tags, dashed empty states / sketch outlines in the brand sheet |
| `--border-control` | `#85919E` | 3.21 | 3.05 | resting border of inputs, selects, textareas and the segmented control (on sunk `#F1F4F6`: 2.91). Hover darkens to `--text-3`, now the same as `--text-2` (6.31); focus keeps the Trust Blue border and ring |
| `--success` (+ bg `#E8F3EE`, line `#B5D7C6`) | `#1F6B4A` | 6.44 | | Eligible; on its bg 5.67 |
| `--warning` (+ bg `#FBF2DE`, line `#E8CF98`) | `#7A5200` | 6.92 | | Needs verification, cautions; on its bg 6.21 |
| `--error` (+ bg `#FBEAE8`, line `#EDB9B4`) | `#A3261F` | 7.36 | | errors, Not eligible, Passed; on its bg 6.32. The only red outside the logo (decided) |
| `--info` | = `--brand` | | | information alerts |
| footer navy | `#20354B` | white on it 12.56 | | footer background (decided; see section 7) |

Rules:

- **Blue means action.** One action colour only. A blue element can be clicked; a blue fill means selected or primary.
- **Coral marks evidence.** It appears beside a quote that was found word for word in the sponsor's announcement. Text the user entered gets a grey rule instead.
- **Red means error, nothing else.** No red anywhere except the logo dot and the error state (`--error #A3261F`, always paired with a word and an icon). Coral stays an accent and is never used as a substitute red.
- **Controls have a 3:1 boundary.** Inputs, selects, textareas and the segmented control use `--border-control`. Checkboxes and radios are native with `accent-color: var(--brand)`; their browser-drawn border already clears 3:1. Dividers keep `--line`.
- **Status colour never works alone.** Every state also has a word and a shape (see section 6).

---

## 3. Type

| Role | Face | Size / line height | Weight |
|---|---|---|---|
| Display (home hero only) | Sora | `clamp(40px, 4.4vw, 64px)` / 1.02, tracking −0.03em (D-19) | 400 |
| Funnel figures (home) | Sora | one size, `clamp(40px, 3.8vw, 56px)` / 0.9, tabular, one baseline (D-18, D-19; was 104 → 84 → 66 → 50 stepping down) | 400 |
| Page title (h1) | Sora | 40 px / 1.1, −0.025em (32 px under 620 px), About included (D-19) | 400 |
| Home section | Sora | 28 px / 1.2, −0.015em (22 px under 620 px; D-19). About sections use the 24 px section role | 400 |
| Section (h2) | Sora | 24 px / 1.25, −0.015em | 500 |
| Sub-section, labels in panels | Inter | 16 px / 1.35 | 600 |
| Body | Inter | 16 px / 1.6 (leads 17 px / 1.55) | 400 |
| Table text, controls | Inter | 15 px | 400–500 |
| Metadata, hints | Inter | 13–14 px | 400 |

Size carries the hierarchy, not weight: Sora stays at 400–500 and gets larger instead of bolder. Nothing in the interface is set below 13 px.

- **Self-hosted fonts.** Both are variable woff2 files in `public/signal/assets/fonts/`, Latin subset, under the SIL Open Font License (`OFL-Inter.txt`, `OFL-Sora.txt`). There are no external font origins.
- **Sentence case everywhere,** including buttons, labels and table headers. No all-caps labels and no tracked-out eyebrows.
- **Tabular numerals** (`font-variant-numeric: tabular-nums`) for dates, amounts, counts and opportunity IDs. IDs use Inter, not a monospace face. Code blocks on the reviewers page use the system monospace stack.
- **Line length:** prose stays under 80 characters per line (72 on the About page, 68 for leads).

---

## 4. Spacing, radii, borders, shadows

**Spacing scale (4 px base):**

| Token | Size |
|---|---|
| `--s1` | 4 |
| `--s2` | 8 |
| `--s3` | 12 |
| `--s4` | 16 |
| `--s5` | 20 |
| `--s6` | 24 |
| `--s7` | 32 |
| `--s8` | 40 |
| `--s9` | 48 |
| `--s10` | 64 |
| `--s11` | 80 |
| `--s12` | 96 |

**Radii:**

| Token | Size | Use |
|---|---|---|
| `--r-1` | 4 px | tags, chips, small controls |
| `--r-2` | 6 px | inputs, buttons, code blocks |
| `--r-3` | 10 px | panels, tables, alerts, cards |

Pills use 999 px and the fit-meter bars 1 px; the header carries no status dot (D-20). No other radii.

**Borders do the separating.** 1 px `--line` between items; `--line-2` around inputs and secondary buttons.

**Shadows** appear only where something floats above the page: `--shadow-pop` (menus, the mobile detail view). The selected segment in a segmented control has a 1 px hairline lift. There are no card shadows and no gradients.

---

## 5. Motion

| Token | Duration | Use |
|---|---|---|
| `--t-fast` | 100 ms | hover and colour changes |
| `--t` | 160 ms | disclosures, chevrons |
| `--t-panel` | 220 ms | the detail view sliding in on small screens |

- Everything stays within 80–240 ms.
- Motion only answers something the person did. The one exception is the spinner while a search runs.
- No entrance animations.
- `prefers-reduced-motion: reduce` cuts every transition and animation to effectively zero, including the slide-in and the spinner.

---

## 6. Icons and status indicators

### Icons

Lucide icons only (lucide.dev, ISC licence; owner decision 2026-12-06), inline in `app.js` (`ICON`, `icon()`) and markup, or as the package's own files in `public/signal/assets/icons/` drawn as CSS masks for status glyphs:

- 24 × 24 viewBox
- 2 px stroke, round caps and joins
- `currentColor`
- drawn at 16–18 px with `aria-hidden="true"`; the button around each icon carries the label

| Icon | Used for |
|---|---|
| close | close the detail panel |
| back (chevron-left) | back to results on small screens |
| up / down (chevrons) | previous / next opportunity |
| ext (external link) | GitHub links in the About page's Documentation list |
| circle-alert / circle-check / circle-x / circle-help | error, success, Not eligible, Needs verification (always beside a word) |
| arrow-right | between the Results funnel steps |
| code / bot / user | who does each step in "How a search works" |

Add new icons only from Lucide, at the same stroke weight. No icon font, no emoji, no text glyphs standing in for icons.

### Illustrations

The About page uses four unDraw illustrations (`public/signal/assets/illustrations/`), recoloured to the existing tokens only (brand blue accent, ink, the line greys, white; people monochrome). Decorative, credited on the page.

### Fit, eligibility and status: three deliberately different treatments

| Indicator | Shape | Words | Notes |
|---|---|---|---|
| **Fit** | three-bar meter (3 / 2 / 1 bars filled), Trust Blue | High · Medium · Low; the rubric tier (Direct, Very strong, Strong, Conditional) appears only in "How this fit was calculated" (owner decision, December 2026); Excluded has no meter | Never a percentage, score or chance of winning |
| **Eligibility** | 16 px circle with a glyph: ✓ green, ? amber, × red | Eligible · **Needs verification** · Not eligible | Kept separate from fit. When the announcement is silent the value is Needs verification, never a guess |
| **Status** | plain text; flags as outlined tags | Posted, Forecasted, Rolling, Watch, Not stated | No colour of its own |
| **Deadlines** | filled dot = sponsor deadline; outlined diamond = internal deadline | date, plus "n days left" or "Passed" | Internal deadline = sponsor deadline − lead time, computed in code |
| **Evidence** | coral rule = found in the announcement; grey rule = your entries | "From the announcement" / "From your entries" | With no support: **"No explicit support found in the provided sources."** |

---

## 7. Footer

**Decided:** the owner chose a navy footer ("Yes, navy footer", December 2026). See `.site-footer` in `app.css`.

| Footer colour | Value | Contrast on navy |
|---|---|---|
| Background | `#20354B` footer navy | |
| Headings | `#FFFFFF` | 12.56:1 |
| Secondary text | `#CFD9E2` | 8.78:1 |
| Links | `#8FB4E8`, underlined; white on hover | 5.90:1 |
| Rules | 1 px white at 20% | decorative |
| Focus ring | 2 px white, 3 px offset | 12.56:1 |

The logo is the on-dark version (`forge-signal-logo-on-dark.svg`, a copy of `logo-final/forge-signal-logo-main-on-dark.svg`), at 140 px wide.

**Full variant** (Home, About, For reviewers, Admin):

1. **Top region,** on a 12-column grid.
   - Brand block, 4 columns: the logo and the disclaimer.
   - Three ruled navigation columns, 8 columns. Every link goes to a real page or anchor:
     - **Explore:** Find funding; Recorded example.
     - **Resources:** How it works (`how-it-works.html`); How fit is rated (`how-it-works.html#rating`); Funding sources (`about.html#what`); Technical documentation.
     - **Information:** About SIGNAL (`about.html#built`); Privacy and data (`about.html#data`); Pilot limitations (`about.html#limits`).
2. **Sign-off:** the shipped, unaltered `forge-signal-logo-stacked-on-dark.svg` at up to 200 px wide, beside the tagline "Research intelligence. Connecting opportunities. Grounded in evidence." in Sora 400, white, 26 px (22 px on phones; D-19, inside 24–28 px; one sentence per line on wide screens). A 20% white rule sits above it. The logo is decorative here (`alt=""`) because the brand block already names it. Stacked below 900 px. This replaced the earlier tonal wordmark (owner decision, open question 5).
3. **Utility strip:** carries both lines, "FORGE SIGNAL · Federal funding · Pilot release" (no ©, D-22) and "© 2026–2030 Shazia Yaqub.", by owner decision ("Keep it", December 2026). The second line comes from baseline `86a224f`. Both variants use the same strip.

**Compact variant** (Find funding, Results, Deadlines, Alert review):

- One brand line: the logo, the disclaimer, and links to About, Privacy and data, and Technical documentation.
- Then the utility strip. No sign-off logo or tagline.

**On phones:** the groups stack, each separated by a rule. The lists are short, so they are not collapsed. There is no newsletter, no social links and no invented legal pages. No inline style or script, and no external origins.

**The disclaimer,** verbatim from the baseline (`86a224f`), on every page:

> FORGE SIGNAL · capstone project, SMU Cox MS in AI in Business. Not an approved or endorsed university service, and not a replacement for university systems.

## 8. Voice and required wording

**Voice:**
- Plain, specific and calm, like a careful research development colleague.
- Active verbs. Buttons say what happens ("Find opportunities", "Review and confirm simulated alert").
- Errors say what happened and what to do next. They never apologise and never blame.

**Never claim:**
- a fit percentage, score or probability
- accuracy, speed or that the tool "learns"
- invented data: amounts, dates, statuses, sources, testimonials or adoption figures
- any source other than Grants.gov as searchable today

**Required wording, verbatim:**

| Wording | Where |
|---|---|
| The capstone disclaimer (section 7), as in baseline `86a224f` | every page footer |
| "Needs verification" | eligibility value |
| "No explicit support found in the provided sources." | evidence with no support |
| "DRAFT. Review and edit before sending." and the "[DRAFT]" subject prefix | the alert draft |
| "Review and confirm simulated alert" | the alert button |
| "Alert recorded. No email was sent." | the alert success message |
| The engine's own limit, access and budget messages | shown verbatim |

---

## Open questions for the owner

Each of these needed a new colour, new wording or a change to the logo files, so none was decided in the kit itself. Questions 1 to 5 have since been answered by the owner; 6 is still open.

1. **Footer navy.** *Decided:* navy footer, built as described in section 7.
2. **Red outside the logo.** *Decided:* keep `--error #A3261F` for errors, Not eligible and passed deadlines. Rule: "No red anywhere except the logo dot and the error state (`--error #A3261F`, always paired with a word and an icon)." No other red; coral stays an accent only.
3. **Input border contrast.** *Decided:* a darker grey for control borders. New token `--border-control #85919E`: 3.21:1 on white, 3.05:1 on the canvas `#F8F9FA` (the suggested `#8A96A3` measured 3.01 and 2.86, so it was darkened until both passed). Used for inputs, selects, textareas and the segmented control; `--line #DDE2E7` stays for panel and table dividers. Hover goes to `--text-3`, focus keeps the Trust Blue ring.
4. **Logo file names.** *Decided:* keep the current file names in the app and in `logo-final`; the mapping table in section 1 is the canonical reference. No files renamed or moved.
5. **Tagline placement.** *Decided:* in the full footer, beside the large stacked logo (section 7). Sentence case.
6. **Logo direction.** `brand-kit.html` ends with two sketches marked "Not adopted":
   - A, modular funnel: the current arcs made strictly modular.
   - B, filter bands: straight narrowing bands.

   Both were prompted by the modular, monochrome reference marks you shared, and both use only the logo's existing navy, white and dot red. The shipped logo is unchanged and still in use. Keep the current mark, or explore one of these further?
