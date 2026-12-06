# Shape brief: The Greenbar Readout (6 Dec 2026) — SUPERSEDED the same day by institutional-intelligence.md

Chosen on the decision page (assigned direction). Covers the marketing site (Persuade) and the product (Operate). Awaiting owner confirmation; no code before it.

## 1. Job and audience
- Research development staff triaging many announcements, and faculty searching for their own work; equal weight. Capstone reviewers are secondary (For reviewers page, footer link).
- Marketing pages: decide to try it. Product pages: get to a short list they can defend.

## 2. Outcome and proof
- Marketing: start a search or open the recorded example from the first viewport.
- Product: reach the rated short list with each quote, source and retrieval date beside its rating.
- Proof is only what exists: the recorded run (787 read, 253 in window, 15 read in full, 7 rated) and its real quotes. No testimonials, counts of users, badges or accuracy figures.

## 3. Selected direction
- Metaphor: a continuous-feed printout of the run, with a researcher's coral pen circling the one line that makes a fit.
- Palette, replacing the navy (#244B70, #20354B):
  - paper #FFFFFF, band #E7F1E8, ink #1C2321, action green #1F4D3A, evidence coral #E98262.
- Two inks: graphite ink for everything, coral for evidence only. Green is the one extra: the primary action, once per screen.
- Coral is about 2.6:1 on white, so it is a mark (circle, underline, rule, border), never text colour. Quoted text stays ink.
- Materials:
  - Greenbar bands with tractor-feed margins as the page ground, not inside the work.
  - Monospaced figures only for IDs, dates, counts and amounts. Prose and headings stay in the sans.
- Raised from the declined worlds:
  - Work sits on white sheets lifted over the banded page (results table, detail panel).
  - Every "Not stated" keeps its labelled, empty slot.
  - One 24 px line grid for rows, bands and figures.
  - Deadlines run down one ruled timeline with tabular stamps (agenda).
- Focal moment (home): a printout of the recorded run, one line circled in coral, its quote lifted onto a white sheet, and the 787 → 253 → 15 → 7 tally at the foot.
- Build path: code-led (HTML/CSS/JS in `public/signal`), no image generation.

## 4. Scope and boundaries
- In scope:
  - Marketing: index, about, how-it-works, technical.
  - Product: the four-step search, results, detail, agenda and alert draft.
  - Shared header and footer.
- Fix all 28 critique findings (F1–F30 in `.impeccable/critique/`).
- Kept as is: the logo, the four-step structure (restyled only), coral for evidence, the facts and the disclaimer wording, and the backend/API.
- Anti-goals:
  - No retro costume: no CRT, scanline or dot-matrix effects, and no mono body text.
  - No saturated "IT green" bands.
  - No heavy dark footers.
  - No invented data or claims.

## 5. States and ranges
- Results: 0 to 15 rated; the recorded run has 7. Titles run to about 200 characters, and agencies to long names.
- Fit and eligibility are shown separately; "Needs verification" and "Not stated" are first-class states.
- Live search waits 1–2 minutes and needs a progress state that names the step it is on.
- Failure states: errors, daily cap reached, budget reached, access code required or wrong.
- The recorded example has no live dependency.

## 6. Interaction and layout
- Home first viewport:
  - Left: the headline and a working search start (Start from: researcher / project / keywords, research areas, Find funding).
  - Right: the printout.
- One scope statement, from one source, used on every page that makes it (F3).
- Product results: fewer layers before the first result (F15). The list and detail are lifted sheets; filters stay in reach. Keyboard order follows the reading order.
- The recorded example opens at `results.html?example=recorded`, not from sessionStorage (F11).
- At 320 px: the printout moves below the search start, the bands thin to a margin rule, and the tables become stacked rows that keep every slot.
- Visible focus on every control, and reduced motion respected.

## 7. Constraints and open decisions
- WCAG 2.1 AA. The static pages are served by FastAPI, so no framework is introduced.
- Typeface: chosen during the build (one sans plus one mono for figures), self-hosted, no new runtime dependency.
- Build order: colorize, layout, quieter, clarify, harden, adapt, polish. Then DESIGN.md is rewritten from the shipped pages.
- Work goes on a branch from main. Merge and deploy only with owner approval.
- Builder must not invent: disclaimer wording, figures, source claims, or any credibility line.
