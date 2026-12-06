# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

Two primary audiences, equally important (owner, 6 Dec 2026):

- **Research development staff at SMU's research office**, screening funding opportunities for faculty. They triage many announcements and must defend a short list to faculty and leadership.
- **Faculty researchers** looking for funding for their own established research areas or a specific project.

Secondary: capstone reviewers at SMU Cox (MS in AI in Business), who read the method and the "For reviewers" technical page.

## Product Purpose

FORGE SIGNAL searches current funding announcements for a researcher, a project description or a topic, and returns a short list of the best-fitting federal, foundation and Texas state opportunities. Each rating comes with the sentence it rests on, quoted word for word from the announcement, so a person can check it before acting.

Success for the pilot (owner): the SMU research office keeps using it after the pilot, and it stands as a strong capstone submission and live demo.

## Positioning

- Every rating quotes the sentence it rests on, and a validator checks each quote against the source text; unsupported quotes are discarded.
- Fit is rated separately from eligibility. When an announcement does not say who may apply, the result says "Needs verification" instead of guessing.
- Ratings come from a fixed, published rubric calculated in code, not chosen by the model.
- It checks only against the research areas the user confirms. It never infers a new research identity from an announcement's keywords.
- A person makes every decision. Nothing is sent or submitted by the system; alerts are drafts for review.

## Operating Context

- Search starts from one of three inputs: a researcher (name plus established research areas), a project description, or keywords.
- The search is a guided four-step flow: search type, research details, search criteria, review. Results lead to a deadline agenda (sponsor and internal deadlines) and a draft alert a person reviews.
- Sources are read live at search time: the Grants.gov public API, the research office's funder list (`backend/funders.json`), and Texas state agency pages found by a web search limited to texas.gov and txdot.gov.
- A recorded example run (Nov 25, 2026, fictional researcher, Grants.gov only) lets anyone see a full result without running a live search.
- A live search takes one to two minutes and costs about $0.64 in model use.

## Capabilities and Constraints

- Hosted on Render (FastAPI backend serving the static pages) with Neon Postgres; GitHub Pages serves static copies.
- Live searches have daily caps, rate limits, a spend budget and optional access codes. These stay in place.
- Runs, inputs and calendars are logged for the pilot report, kept 90 days, then archived; only the administrator sees them.
- Users must enter public information only: no student records, health information or other restricted data.
- Deadlines are never invented: a missing value stays "Not stated".
- Open decision: the not-endorsed disclaimer. Today the product is a capstone project and "not an approved or endorsed university service". The owner says it is on its way to becoming an SMU research office tool; the wording changes only once that status is confirmed. Until then the current disclaimer stays.

## Brand Commitments

- Name: FORGE SIGNAL (SIGNAL in running text).
- The FORGE SIGNAL logo stays as it is (`public/signal/assets/`).
- Coral marks quoted evidence, and only evidence.
- The four-step search structure stays; it may be restyled.
- Voice: plain, exact and calm. Say what it does not do. Use units, identifiers and dates; never round a known value or fill a missing one.
- Never borrow credibility: no logos of others, testimonials, badges, user counts, accuracy figures or "trusted by" lines.
- Copyright line: © 2026–2030 Shazia Yaqub.

## Evidence on Hand

- The recorded example run: `public/signal/recorded-run.js` (787 announcements read, 253 in the deadline window, 15 read in full, 7 rated).
- The funder list: `backend/funders.json` (10 foundations, read 6 Dec 2026).
- Live run records in the admin run log (administrator only).
- Research behind the current design: `docs/research/TRUST-STUDY.md`, `docs/research/REFERENCE-STUDY.md`.
- Absent, and not to be invented: user testimonials, adoption numbers, accuracy figures, endorsements.

## Product Principles

1. Evidence at the point of the claim: every rating shows its quote, source and retrieval date beside it.
2. Say what it is not: scope and limits stay visible wherever a search starts or results appear.
3. Exact or "Not stated": never guess a deadline, eligibility or amount.
4. People decide: the product screens and drafts; it never acts on anyone's behalf.
5. One source of truth for figures and scope: counts and source claims come from one place so pages never disagree.

## Accessibility & Inclusion

WCAG 2.1 AA: text contrast, visible focus, keyboard operation of the guided search and results, and usable layouts at 320 px wide.
