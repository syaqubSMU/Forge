---
name: FORGE SIGNAL
description: Funding screening for research offices. Trust Blue and coral (BRAND_KIT system, restored 7 Dec 2026).
colors:
  page: "#F2F5F9"
  raised: "#FFFFFF"
  on-action: "#FFFFFF"
  sunken: "#E9EEF4"
  sunken-deep: "#DDE4EC"
  graphite: "#18232D"
  graphite-body: "#2E3A45"
  graphite-quiet: "#56616D"
  border-hairline: "#DDE4EC"
  border-firm: "#C3CDD8"
  border-strong: "#9AA7B5"
  border-control: "#7A8696"
  trust-blue: "#244B70"
  trust-blue-hover: "#1B3A58"
  trust-blue-press: "#152E46"
  trust-blue-tint: "#EAF0F6"
  trust-blue-tint-deep: "#D6E2EE"
  coral: "#E98262"
  coral-ink: "#B23B2A"
  coral-tint: "#FCEFEA"
  coral-hover: "#F09A7E"
  logo-navy: "#213159"
  sky: "#DCEBF8"
  sky-deep: "#A9CDEE"
  success: "#244B70"
  success-bg: "#EAF0F6"
  success-line: "#C3D3E3"
  warning: "#B23B2A"
  warning-bg: "#FCEFEA"
  warning-line: "#F3C3B4"
  error: "#A3261F"
  error-bg: "#FBEAE8"
  error-line: "#EDB9B4"
typography:
  display:
    fontFamily: "Sora, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(38px, 3.6vw, 52px)"
    fontWeight: 580
    lineHeight: 1.04
    letterSpacing: "-0.035em"
  headline:
    fontFamily: "Sora, ui-sans-serif, system-ui, sans-serif"
    fontSize: "40px"
    fontWeight: 560
    lineHeight: 1.08
    letterSpacing: "-0.03em"
  headline-work:
    fontFamily: "Sora, ui-sans-serif, system-ui, sans-serif"
    fontSize: "24px"
    fontWeight: 560
    lineHeight: 1.25
    letterSpacing: "-0.015em"
  question:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "clamp(26px, 2.2vw, 32px)"
    fontWeight: 580
    lineHeight: 1.15
    letterSpacing: "-0.025em"
  title:
    fontFamily: "Sora, ui-sans-serif, system-ui, sans-serif"
    fontSize: "26px"
    fontWeight: 560
    lineHeight: 1.2
    letterSpacing: "-0.02em"
  subtitle:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 600
    lineHeight: 1.35
  body:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.55
    fontFeature: "\"ss01\""
  body-small:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.5
  label:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "13px"
    fontWeight: 500
    lineHeight: 1.4
  kind-label:
    fontFamily: "Inter, ui-sans-serif, system-ui, sans-serif"
    fontSize: "11px"
    fontWeight: 600
    letterSpacing: "0.03em"
  identifier:
    fontFamily: "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"
    fontSize: "0.92em"
    fontWeight: 400
    letterSpacing: "-0.01em"
    fontFeature: "\"tnum\""
rounded:
  sm: "4px"
  md: "8px"
  lg: "12px"
spacing:
  s1: "4px"
  s2: "8px"
  s3: "12px"
  s4: "16px"
  s5: "20px"
  s6: "24px"
  s7: "32px"
  s8: "40px"
  s9: "48px"
  s10: "64px"
  s11: "80px"
  s12: "96px"
components:
  button-primary:
    backgroundColor: "{colors.trust-blue}"
    textColor: "{colors.raised}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "40px"
  button-primary-hover:
    backgroundColor: "{colors.trust-blue-hover}"
  button-primary-active:
    backgroundColor: "{colors.trust-blue-press}"
  button-primary-large:
    backgroundColor: "{colors.trust-blue}"
    textColor: "{colors.raised}"
    rounded: "{rounded.md}"
    padding: "0 24px"
    height: "48px"
  button-secondary:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.md}"
    padding: "0 16px"
    height: "40px"
  button-disabled:
    backgroundColor: "{colors.sunken}"
    textColor: "{colors.graphite-quiet}"
    rounded: "{rounded.md}"
  input:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.md}"
    padding: "9px 12px"
    height: "40px"
  segmented:
    backgroundColor: "{colors.sunken}"
    rounded: "{rounded.lg}"
    padding: "3px"
  segmented-selected:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.md}"
    height: "36px"
  option-row:
    backgroundColor: "{colors.raised}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.md}"
    padding: "20px 20px 20px 24px"
  option-row-selected:
    backgroundColor: "{colors.trust-blue-tint}"
  card:
    backgroundColor: "{colors.raised}"
    rounded: "{rounded.lg}"
    padding: "24px"
  detail-panel:
    backgroundColor: "{colors.raised}"
    rounded: "{rounded.lg}"
    width: "clamp(380px, 30vw, 480px)"
  chip:
    backgroundColor: "{colors.trust-blue-tint}"
    textColor: "{colors.graphite}"
    rounded: "{rounded.sm}"
    padding: "2px 2px 2px 8px"
  tag-warning:
    backgroundColor: "{colors.warning-bg}"
    textColor: "{colors.warning}"
    rounded: "{rounded.sm}"
    padding: "1px 8px"
  not-stated-slot:
    textColor: "{colors.graphite-quiet}"
    rounded: "{rounded.sm}"
    padding: "0 6px"
---

# Design System: FORGE SIGNAL

## Overview

**Creative North Star: "Institutional Intelligence"**

A calm, light, cool-neutral workspace that reads like a well-run research office's tools, not a pitch. Ink type on a cool off-white page, white raised work surfaces, and one Trust Blue (#244B70) reserved for the primary action and quiet selection states. The one expressive colour is coral, and it means exactly one thing: this sentence was quoted from the source.

Density follows the work. Marketing pages (Home, How it works, About, Technical documentation) have a larger title and generous section padding; the product surfaces (Find funding, Results, Deadlines, Alert draft) set titles at work scale and pack data into tables and a detail panel. Both shells share one stylesheet, `public/signal/app.css`, which holds every token in `:root`.

The system keeps three kinds of information visibly apart everywhere they appear: **confirmed** (quoted word for word, coral mark), **inferred** ("SIGNAL's reading", hollow marker) and **not stated** (a dashed empty slot with a word in it). Status is always a word plus a shape, never colour alone.

**Key Characteristics:**
- Light-first cool neutrals, ink text, one Trust Blue accent, coral only for evidence.
- Sora for headings, Inter for body, system monospace for identifiers only, tabular numerals for every quantity.
- 4 px grid; radii 4 / 8 / 12; two elevations (e1 controls, e2 raised work surfaces).
- Hairline rules and tonal surfaces over boxes; tables run edge to edge inside one raised frame.
- One expressive motion sequence (home reveal); everything else is a short state transition.

## Colors

Three colours play together: dark blue (logo navy and Trust Blue), light blue (the cool page and a sky wash on the home hero) and coral. Trust Blue is the action colour across the product; coral marks evidence and carries one call to action, on the home page only.

### Primary
- **Trust Blue** (trust-blue): the one primary button per view, current step in the guided search, selected option rows and table rows (as trust-blue-tint), the final bar of the home funnel, focus rings (`--focus`). Hover and press darken to trust-blue-hover and trust-blue-press.
- **Trust Blue Tint** (trust-blue-tint, trust-blue-tint-deep): selected rows, filter chips, the picked row in the home demo, text selection and input focus halo.

### Secondary
- **Evidence Coral** (coral): marks only. The 3 px left rule on a quote, the 2 px underline on `<mark>`, the dot of a "Quoted from the source" kind label.
- **Evidence Ink** (coral-ink): the only coral used as text, for evidence labels and "check this" status (5.9:1 on white).
- **Home Call To Action** (coral, coral-hover): the home hero's "Find funding" is the one coral button in the product: coral fill, ink text (5.95:1), hover coral-hover (7.3:1), navy focus ring.

### Home accents
- **Logo Navy** (logo-navy): the home headline's first sentence (11.7:1 on the page) and the logo. The second sentence is Trust Blue, with a 3 px coral underline under "sentence".
- **Sky** (sky, sky-deep): a soft diagonal wash across the home hero only, page colour on the left fading to sky on the right. No circles or orbs.
- **Signal lines:** the logo's three arcs (navy, coral, white) drawn thin (3 px) and faint (14 to 60% opacity) behind the home video; hidden on phones.

### Neutral
- **Page** (page): the canvas behind everything; also the hover tint on result rows and the demo title bar.
- **Raised** (raised): cards, tables, detail panel, option rows, header (at 97% opacity), footer.
- **Sunken** (sunken, sunken-deep): the guided-search rail, the funnel band on home, segmented-control track, disabled controls, inline `code`, the recorded-example strip.
- **Graphite** (graphite): headings, strong text, values. **Graphite Body** (graphite-body): running text. **Graphite Quiet** (graphite-quiet): hints, labels, captions, metadata.
- **On Action** (on-action): text on Trust Blue fills, the current step number and filled status marks. **Scrim**: graphite at 35% behind a confirmation dialog. The header's 97% white is `--header-bg`.
- **Borders**: hairline for row and section rules; firm for tags and option rows; strong for link underlines and arrows; control for input and segmented outlines (3:1 boundary).

### Status
No green, brown or amber anywhere (owner, 7 Dec). Positive status (Eligible, a completed check) is Trust Blue on the blue tint; "check this" (Needs verification) is coral-ink on the coral tint; errors alone are red. Each status still carries a word and an icon.

### Named Rules
**The Evidence Only Rule.** Coral appears beside text quoted from a source, as the underline under the promise on the home headline, and on the one home call to action. Never on other buttons, charts, the guided search, or as body text; as text, only coral-ink on an evidence label.

**The One Action Rule.** Each view has one primary button: trust-blue everywhere, coral on the home hero only. Everything else is secondary (white with a firm border), quiet (text link) or a link.

**The Word And Shape Rule.** Every status carries a word and a shape: fit is a word plus a three-step meter, eligibility a word plus a Lucide icon, deadlines a filled dot (sponsor) or hollow diamond (internal).

## Typography

**Display Font:** Sora (self-hosted variable woff2, 400 to 800), falling back to ui-sans-serif / system-ui
**Body Font:** Inter (self-hosted variable woff2, 400 to 700)
**Label/Mono Font:** system monospace, for identifiers (opportunity numbers, keyboard hints, code) only

**Character:** One sans family at mid weights (560 to 600 for headings, 400 to 500 for text) with tight negative tracking on large sizes. Precise and quiet rather than editorial.

### Hierarchy
- **Display** (580, clamp 38 to 52 px, 1.04): the home headline only, max 17ch, its second sentence in graphite-quiet as a two-tone continuation.
- **Headline** (560, 40 px, 1.08; 32 px under 620 px): marketing page titles.
- **Headline, work** (560, 24 px, 1.25): titles on product surfaces; the Results run title is 22 px.
- **Question** (580, clamp 26 to 32 px, 1.15): the one question per step in Find funding.
- **Title** (560, 26 px, 1.2; 22 px on phones): section headings.
- **Subtitle** (600, 16 px): h3, rail and side-list headings; detail-panel h2 is 500, 20 px.
- **Body** (400, 16 px, 1.55): running text; lead paragraphs 17 px (15 px on work surfaces). Prose and leads are capped at 35em, about 72 characters (`ch` runs wide in the body face: 68ch came to about 95 characters). Table cells and code keep their width.
- **Small** (400, 14 px, 1.5): hints, table-adjacent copy. Tables are 15 px.
- **Label** (500, 13 px): table headers, field labels in toolbars, provenance lines, captions.
- **Kind label** (600, 11 px, 0.03em, uppercase): the confirmed / inferred classifier beside an evidence heading, and agenda month group rows (12 px). Nowhere else.

### Named Rules
**The Mono For IDs Rule.** System monospace sets identifiers and code. Funnel figures and quantities stay in Inter with tabular numerals.

**The Tabular Rule.** Every quantity, date and count uses `font-variant-numeric: tabular-nums`.

## Layout

- **Grid:** 4 px base. Spacing steps s1 to s12 (4, 8, 12, 16, 20, 24, 32, 40, 48, 64, 80, 96).
- **Containers:** `.wrap` 1200 px (product pages use `.wrap.wide`, 1440 px; prose `.wrap.narrow`, 800 px), 24 px gutters, 16 px under 520 px.
- **Header:** sticky, 64 px, white at 97% with a hairline. Becomes static and wraps under 760 px; controls reach 44 px there.
- **Two shells:** `data-shell="marketing"` (nav plus one "Open SIGNAL" button) and `data-shell="product"` (Find funding / Results nav, source stamp, quiet "About SIGNAL" link hidden under 520 px). Results-area pages add `.runnav` tabs with a 2 px graphite underline on the current tab.
- **Home:** hero grid 5fr / 7fr (headline, lead, start form | live demo), stacking under 1100 px; then the funnel band on sunken; then principles as two-column rows.
- **Results workspace:** single column; at 1280 px and up a detail panel opens beside the table at clamp(380 px, 30vw, 480 px) and the table drops to Opportunity, Fit and deadline. Under 1280 px the panel is a full-screen view with a back button.
- **Find funding:** 300 px sunken guide rail (sticky, self-scrolling) beside a white form column max 600 px plus padding, with a sticky action bar at the bottom. Under 1024 px the rail collapses to a step count above the form.
- **Docs pages:** 200 px sticky section nav beside a 760 px article; single column under 960 px.
- **Breakpoints:** 520, 620, 760, 960, 1024, 1100, 1280 px.
- **Touch:** 44 px targets under 760 px (WCAG 2.5.8's 24 px is the floor).

## Elevation & Depth

Hybrid: depth is mostly tonal (page / raised / sunken) and hairline rules, with two purposeful shadows. Each shadow begins with a 1 px ring at 7% graphite, so raised surfaces need no separate border.

### Shadow Vocabulary
- **e1, controls** (`0 0 0 1px rgba(28,35,33,.07), 0 1px 2px rgba(28,35,33,.05)`): table frames, the home start form, option rows, stacked result cards, principle crops, the funnel list, the alert draft textarea.
- **e2, raised work surfaces** (`0 0 0 1px rgba(28,35,33,.07), 0 2px 4px rgba(28,35,33,.03), 0 18px 40px -22px rgba(28,35,33,.28)`): the detail panel and the home demo window only.

### Named Rules
**The Two Levels Rule.** Only e1 and e2 exist. Cards and panels with a border (`.card`, `.panel`) are flat.

## Shapes

Gently squared corners: 4 px for tags, chips, kind slots, inline code and focus rings; 8 px for buttons, inputs, option rows and segmented options; 12 px for cards, tables, the detail panel, alerts and the segmented track. Full-screen panels drop to 0. Circles only for step numbers, status icon discs and the kind-label dot. Bars in the funnel use 2 px. Section structure is drawn with 1 px hairlines; a 1 px graphite rule marks the top of a strong list (principles, pipeline, review list, the "Next" block, agenda month groups).

## Components

### Buttons
- **Shape:** 8 px radius, 40 px tall (48 px for `.lg` and the guided action bar; 44 px under 760 px), 500 weight, 15 px.
- **Primary:** trust-blue fill, white text, trust-blue border. Hover trust-blue-hover, press trust-blue-press.
- **Home primary (`.btn-coral`):** coral fill, ink text, hover coral-hover. Home hero only.
- **Secondary / ghost:** white, graphite text, firm border; hover turns the border graphite.
- **Quiet:** text-only, no padding, underlines on hover. Used for inline actions.
- **Disabled:** sunken fill, hairline border, graphite-quiet text (5.6:1), always beside a reason.
- **Icon button:** 36 px square, transparent, page-tint on hover; used in the detail-panel header.

### Segmented control
Native radios inside a sunken track (3 px padding, 12 px radius, control-colour border). Options are 36 px tall, 14 px / 500, graphite-quiet. Checked option becomes a white 8 px pill with a firm 1 px ring; focus shows the 2 px Trust Blue ring. Arrow keys move between options. Full width under 520 px and inside the home start form.

### Option rows (guided search)
White, 8 px radius, firm border plus e1, icon / text / radio columns (24 px, 1fr, 20 px). Title 17 px / 500, description 14 px quiet. Hover strengthens the border; checked fills trust-blue-tint with a trust-blue border and 1 px trust-blue ring; the row carries the focus ring, not the radio. A `.compact` variant drops the icon.

### Inputs / Fields
- **Style:** white, 1 px control border, 8 px radius, 40 px (46 px in guided steps), 15 px text. Label 15 px / 500 graphite above, hint 14 px quiet below.
- **Focus:** border turns trust-blue with a 3 px trust-blue-tint-deep halo.
- **Error:** error border and error-bg halo; message is 13 px / 500 error text with a Lucide circle-alert icon.
- **Disabled:** sunken fill.

### Tables
One raised frame (white, 12 px, e1) with row hairlines, 13 px / 500 quiet headers and 15 px cells. Result rows are clickable: page-tint on hover, trust-blue-tint when selected. **Under 1024 px** the results table stacks: the header hides and each row becomes its own raised card (white, 12 px, e1, 16 px padding) laid out as an auto-fill grid of 150 px cells, each cell labelled by its `data-label`; the selected card gets a 2 px inset trust-blue ring. The deadlines agenda stacks into plain hairline-separated blocks instead.

### Detail panel
White, 12 px, e2, sticky under the header at 1280 px and up; a full-screen view with a 240 ms slide-in below that. Sticky head with crumb, previous / next and close icon buttons. Body sections, 32 px apart: title (20 px / 500), IDs, verdict (fit and eligibility), facts as a two-column definition grid with hairlines, "Why it matches" (inferred), "Evidence" (confirmed quotes), and a "Next" block topped by a graphite rule.

### Kind labels and evidence
- **Confirmed:** `.quote` with a 3 px coral left rule, 16 px / 1.6 graphite quote, 13 px source line; `<mark>` is a 2 px coral underline offset 4 px. Heading carries a kind label in coral-ink with a coral dot.
- **Inferred:** heading kind label "SIGNAL's reading" in graphite-quiet with a hollow 1.5 px ring dot.
- **Not stated:** inside the detail panel and facts, a dashed firm-border 4 px slot, 13 px quiet text ("Not stated", "Not specified").

### Status vocabulary
- **Fit:** 15 px / 600 word plus a three-bar meter (6 / 10 / 14 px bars, trust-blue when lit, firm-border when not).
- **Eligibility:** 14 px / 500 word with a Lucide icon in success, error or warning.
- **Tags:** 13 px / 500, 4 px radius, firm border; `.warn` and `.sim-tag` ("Simulated sending") in warning tones.
- **Alerts:** 12 px radius, tinted background and line per status, an icon plus a heading; neutral info uses sunken.
- **Chips:** trust-blue-tint, 4 px, 13 px, with a 24 px remove button.

### Navigation
Header nav links are 15 px / 500 graphite-quiet, full header height, current page marked by a 2 px graphite inset underline. Run tabs use the same treatment as a bottom border. The guided search uses a step list with 22 px numbered circles: current is Trust Blue filled, done shows a Trust Blue check on trust-blue-tint, earlier steps are underlined buttons.

### Footer
Light and short: white with a top hairline, 13 px quiet. One row (28 px logo, link list pushed right; wraps under 760 px), then a fine-print row above a hairline with the capstone disclaimer and copyright. Links are 14 px graphite, 44 px tall under 760 px.

### Home workspace demo (signature)
A white e2 window built from the recorded run: a page-tinted title bar with the search name and the funnel tally, a list of announcements (mono ID, title, fit meter) beside a detail column. The detail column starts at 50% opacity so it is never empty. When scrolled into view, set-aside rows recede to 32% opacity; 900 ms later the best fit's row fills trust-blue-tint, the detail comes to full opacity, and its quoted sentence is underlined in coral from left to right (0.9 s, ease-out, 250 ms delay). With reduced motion, or without IntersectionObserver, it renders in the finished state.

### Motion
Durations 120 ms (controls), 180 ms (default), 240 ms (panels), 420 ms (the reveal); easing `cubic-bezier(.2,.7,.2,1)` and `cubic-bezier(.16,1,.3,1)`. `prefers-reduced-motion` collapses every animation and transition to 0.01 ms.

## Do's and Don'ts

### Do:
- **Do** keep confirmed, inferred and not-stated information in visibly different treatments wherever a rating is explained.
- **Do** use the product vocabulary in UI copy: "Results", "Set aside", "Alert draft", "Needs verification".
- **Do** pair every status colour with a word and a shape (meter, Lucide icon, dot or diamond).
- **Do** use trust-blue for one primary action per view and for selection; use trust-blue-tint for selected rows, chips and options.
- **Do** stack wide tables into labelled raised cards under 1024 px rather than scrolling them sideways.
- **Do** build icons from Lucide files drawn as CSS masks so they take the text colour.
- **Do** keep type restrained: work-surface titles at 24 px, marketing titles at 38 px, the home headline and page titles at most 38 px (600 weight, second sentence 400), page titles in ink, the home lead at 17 px.

### Don't:
- **Don't** use coral for anything other than an evidence mark, the home headline underline or the home call to action, or as text in any colour but coral-ink.
- **Don't** add a third shadow level, glassmorphism, circles or orbs; the only gradient is the home hero's sky wash.
- **Don't** use retro, printout, tractor-feed, handwritten or highlighter metaphors; the coral mark is an underline or rule, never a highlighter fill.
- **Don't** use radial charts, bento grids or gamification; quantities are figures and to-scale bars.
- **Don't** set monospace on prose, headings or quantities.
- **Don't** let colour alone carry a status.
