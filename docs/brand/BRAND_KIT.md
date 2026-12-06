# FORGE SIGNAL brand kit

This kit describes the brand as the interface uses it on branch `redesign/ui`. The logo files and their rules come from `logo-final/LOGO_USAGE.md` and are unchanged. Every colour, size and ratio below is taken from `public/signal/app.css`. Where the kit and the owner's rules still disagree, the item is listed under [Open questions](#open-questions-for-the-owner) and not decided here.

Visual sheet: [`brand-kit.html`](brand-kit.html). It shows the logo versions, construction and clear space, colour, type, indicators and scales, built on the real `app.css` and self-hosted fonts. Open it from disk; it uses no external origins. Its small monospace annotations belong to the sheet only; the interface never uses a monospace face for labels.

Tagline: **Research intelligence. Connecting opportunities. Grounded in evidence.**
Where the tagline appears in the interface is still to be decided (see open questions).

---

## 1. Logo

FORGE is the parent name. SIGNAL is its first tool. The artwork must not be redrawn, re-spaced or recoloured.

### Canonical files

The app ships byte-identical copies of the `logo-final` artwork under shorter names. Checked by SHA-256.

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

The dot is the only red in the brand.

### Clear space and size

- **Clear space:** at least the height of the funnel's top arc (about one third of the logo's height) on every side.
- **Minimum widths:**
  - main logo: 140 px
  - showcase: 200 px
  - full icon: 32 px; below that use `forge-signal-icon.svg`, which has two arcs and a bolder dot

### Misuse

- Redrawing letters or arcs, or changing their spacing.
- Recolouring the dot or adding any other red.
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
| `--text-3` | `#68737D` | 4.84 | 4.59 | metadata (smallest text allowed in this colour: 12 px) |
| `--brand` Trust Blue | `#244B70` | 9.07 | 8.60 | buttons, links, focus, selection; white on it 9.07 |
| `--brand-hover` / `--brand-press` | `#1B3A58` / `#152E46` | 11.71 / – | | hover and pressed |
| `--brand-tint` / `--brand-tint-2` | `#EAF0F6` / `#D6E2EE` | | | selected row, AI step, chips; ink on tint 13.89 |
| `--coral` | `#E98262` | 2.68 | 2.54 | accent only: the rule beside a verified quote and `mark` underlines. **Never text** |
| `--coral-ink` / `--coral-tint` | `#9A4A22` / `#FCEFEA` | 6.22 | | reserved for coral-tinted labels |
| `--canvas` / `--surface` / `--sunk` | `#F8F9FA` / `#FFFFFF` / `#F1F4F6` | | | page, panels, wells |
| `--line` / `--line-2` / `--line-3` | `#DDE2E7` / `#C5CDD5` / `#9DA9B5` | 1.30 / 1.61 / 2.39 | | dividers / input borders / input hover |
| `--success` (+ bg `#E8F3EE`, line `#B5D7C6`) | `#1F6B4A` | 6.44 | | Eligible; on its bg 5.67 |
| `--warning` (+ bg `#FBF2DE`, line `#E8CF98`) | `#7A5200` | 6.92 | | Needs verification, cautions; on its bg 6.21 |
| `--error` (+ bg `#FBEAE8`, line `#EDB9B4`) | `#A3261F` | 7.36 | | errors, Not eligible, Passed; on its bg 6.32 |
| `--info` | = `--brand` | | | information alerts |
| footer navy (owner rule) | `#20354B` | white on it 12.56 | | **not used yet** (see open questions) |

Rules:

- **Blue means action.** One action colour only. A blue element can be clicked; a blue fill means selected or primary.
- **Coral marks evidence.** It appears beside a quote that was found word for word in the sponsor's announcement. Text the user entered gets a grey rule instead.
- **Status colour never works alone.** Every state also has a word and a shape (see section 6).

---

## 3. Type

| Role | Face | Size / line height | Weight |
|---|---|---|---|
| Display (home hero only) | Sora | `clamp(36px, 4.4vw, 54px)` / 1.08, tracking −0.028em | 600 |
| Page title (h1) | Sora | 30 px / 1.2, −0.015em | 600 |
| Home section (h2.big) | Sora | 28 px / 1.2 | 600 |
| Section (h2) | Sora | 20 px / 1.3, −0.01em | 600 |
| Sub-section, labels in panels | Inter | 14–16 px / 1.4 | 600 |
| Body | Inter | 15 px / 1.6 (home lead 17 px / 1.55) | 400 |
| Table text, controls | Inter | 13–14 px | 400–500 |
| Metadata, hints | Inter | 12–13 px | 400 |

- **Self-hosted fonts.** Both are variable woff2 files in `public/signal/assets/fonts/`, Latin subset, under the SIL Open Font License (`OFL-Inter.txt`, `OFL-Sora.txt`). There are no external font origins.
- **Sentence case everywhere,** including buttons, labels and table headers. No all-caps labels and no tracked-out eyebrows.
- **Tabular numerals** (`font-variant-numeric: tabular-nums`) for dates, amounts, counts and opportunity IDs. IDs use Inter, not a monospace face. Code blocks on the reviewers page use the system monospace stack.
- **Line length:** prose stays under 80 characters per line (72 on the Methodology page, 68 for leads).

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

Pills use 999 px, status dots 50%, and the fit-meter bars 1 px. No other radii.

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

Lucide-style inline SVG, defined in `app.js` (`ICON`, `icon()`):

- 24 × 24 viewBox
- 2 px stroke, round caps and joins
- `currentColor`
- drawn at 16–18 px with `aria-hidden="true"`; the button around each icon carries the label

| Icon | Used for |
|---|---|
| close | close the detail panel |
| back (chevron-left) | back to results on small screens |
| up / down (chevrons) | previous / next opportunity |
| ext (external link) | reserved for links that open a new tab |

Add new icons from the same family and at the same stroke weight. No icon font and no emoji.

### Fit, eligibility and status: three deliberately different treatments

| Indicator | Shape | Words | Notes |
|---|---|---|---|
| **Fit** | three-bar meter (3 / 2 / 1 bars filled), Trust Blue | High · Medium · Low, plus the rubric tier in grey (Direct, Very strong, Strong, Conditional); Excluded has no meter | Never a percentage, score or chance of winning |
| **Eligibility** | 16 px circle with a glyph: ✓ green, ? amber, × red | Eligible · **Needs verification** · Not eligible | Kept separate from fit. When the announcement is silent the value is Needs verification, never a guess |
| **Status** | plain text; flags as outlined tags | Posted, Forecasted, Rolling, Watch, Not stated | No colour of its own |
| **Deadlines** | filled dot = sponsor deadline; outlined diamond = internal deadline | date, plus "n days left" or "Passed" | Internal deadline = sponsor deadline − lead time, computed in code |
| **Evidence** | coral rule = found in the announcement; grey rule = your entries | "From the announcement" / "From your entries" | With no support: **"No explicit support found in the provided sources."** |

---

## 7. Footer

The footer is the same on every page:

- **Logo,** with the capstone disclaimer beneath it.
- **Product:** Find funding, Recorded example, Methodology, For reviewers.
- **Pilot scope:** Federal opportunities from Grants.gov; State and foundation sources are not yet searchable; Privacy and run logging.
- **Bottom line:** © 2026–2030 Shazia Yaqub, and "Sponsor pages and your institution's systems remain the official record."

There are no social links, newsletter or invented legal pages.

The capstone disclaimer, verbatim:

> A capstone project for the SMU Cox MS in AI in Business. Not an approved or endorsed university service, and not a replacement for your institution's grants, pre-award or compliance systems.

The owner's rule says the footer is navy `#20354B`. Today it is on the light canvas (see open questions).

---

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
| The capstone disclaimer (section 7) | every page |
| "Needs verification" | eligibility value |
| "No explicit support found in the provided sources." | evidence with no support |
| "DRAFT. Review and edit before sending." and the "[DRAFT]" subject prefix | the alert draft |
| "Review and confirm simulated alert" | the alert button |
| "Alert recorded. No email was sent." | the alert success message |
| The engine's own limit, access and budget messages | shown verbatim |

---

## Open questions for the owner

These are not decided in this kit, because each needs a new colour, new wording or a change to the logo files.

1. **Footer navy.** Your rule is a navy `#20354B` footer, but the redesign footer is light. Switch to navy, with white logo version, `#CFD9E2` text (8.78:1) and `#8FB4E8` links (5.90:1)? Or keep light?
2. **Red outside the logo.** The rule is "no red except the logo dot", but `--error #A3261F` (a dark red) marks errors, Not eligible and passed deadlines, which is the convention users expect. Keep it, or replace it with a non-red error colour?
3. **Input border contrast.** Input borders (`#C5CDD5`) are 1.61:1 against white. WCAG 2.2 asks for 3:1 for control boundaries. The fix needs a darker border: either an existing token such as `--text-3` (4.84:1, heavier look) or a new grey near `#8A96A3` (about 3:1).
4. **Logo file names.** The shipped files are exact copies of `logo-final` under shorter names. Rename them in the app to the canonical names, or keep the mapping table above?
5. **Tagline placement.** Where should "Research intelligence. Connecting opportunities. Grounded in evidence." appear? For example, under the footer logo, or in the page title meta. It is not used in the interface yet.
6. **Logo direction.** `brand-kit.html` ends with two sketches marked "Not adopted":
   - A, modular funnel: the current arcs made strictly modular.
   - B, filter bands: straight narrowing bands.

   Both were prompted by the modular, monochrome reference marks you shared, and both use only the logo's existing navy, white and dot red. The shipped logo is unchanged and still in use. Keep the current mark, or explore one of these further?
