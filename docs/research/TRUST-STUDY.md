# 17. Trust study: how finance and funding platforms earn trust, and what FORGE SIGNAL adopts

Date: 6 December 2026. Method:
- Public pages only. No sign-ins and nothing submitted.
- Pages were read with fetch agents. FORGE was captured on the replay harness (127.0.0.1:8773, offline, no billable calls).
- Every observation below cites the page it came from.
- Quotes are kept under 12 words. Everything else is paraphrase.
- Nothing was copied: no layout, asset or wording is reused.

## 1. Platforms and pages

| Platform | Kind | Pages read | Not studied (and why) |
|---|---|---|---|
| Stripe | Payments | stripe.com, /about, /pricing, docs.stripe.com/security | status.stripe.com (rendered only "Loading…") |
| Mercury | Banking for startups | mercury.com, /security, /about, /pricing, /legal, /how-mercury-works | status page, trust centre, footnote bodies |
| Ramp | Spend management | ramp.com, /security, /pricing, /about-us | trust.ramp.com, state disclosures |
| Wise | Money transfer | wise.com, /pricing, /us/safety-and-security, /us/pricing/send-money, /us/compare, /about | status.wise.com, mid-market rate page |
| Plaid | Bank data network | plaid.com, /safety, /company, /how-we-handle-data, /legal (partly) | /about (404), my.plaid.com |
| Candid | Nonprofit and funder data | candid.org, /about, /about/our-data, /about/our-data/data-sources, /about/our-team, /about/financials, seal page; guidestar.org | Public profile (client-rendered; only the logo came through) |
| Instrumentl | Grant discovery | instrumentl.com, /about, /browse-grants (partly summarised), /grants/global-impact-grants, /capability/discover, /privacy-policy | Help centre, status page; fields behind log-in |
| Grants.gov | US federal grants portal | grants.gov, /search-grants, /support, /support/about-grants-gov, notices, maintenance calendar | An opportunity detail page (results are client-rendered) |
| NIH RePORT | NIH funding data | report.nih.gov, /about, /faqs | reporter.nih.gov itself (empty shell), a project detail page |
| Dimensions | Research data (Digital Science) | dimensions.ai, /dimensions-data, /why-dimensions | app.dimensions.ai (empty response) |

## 2. What each platform does, against the checklist

Ratings, from the pages read: ● strong, ◐ partial, ○ absent or weak.

| | Identity | Provenance and freshness | Method | Security and privacy | Precision | Restraint | Shows uncertainty | Consistency | Proof |
|---|---|---|---|---|---|---|---|---|---|
| Stripe | ● LLC in footer; "Stripe is not a bank" footnote | ◐ figures dated by year only | ● fee build-up line by line (/pricing) | ● PCI L1, SOC reports, bug bounty (docs/security) | ● "2.9% + 30¢", "$15.00" per dispute | ○ long, many calls to action | ● "historical uptime", "Exclusions apply" | ◐ API volume differs between home and pricing | logos, named testimonials, certifications with evidence links |
| Mercury | ◐ partner banks named, own entity not | ◐ waivers dated; an article's byline conflicts with its body | ● "how Mercury makes money" FAQ (/pricing) | ● SOC 2 report by email, TOTP not SMS (/security) | ● prices, "$15 OUR" fee | ◐ product pages use one call to action | ● footnote on almost every figure; "not an FDIC-insured bank" on every page | ○ partner banks and customer counts differ between pages | named testimonials, press links |
| Ramp | ● entity, address, phone, NMLS IDs (footer) | ● "Rate is accurate as of 12/06/2026" (/pricing) | ● yield method and fee explained (/pricing) | ◐ SOC 2 and PCI named, no evidence route | ● per-seat prices, "$.65 per IRS filing" | ○ three hero claims, repeated calls to action | ● "Investing involves risk…" | ◐ "tens of thousands" vs "85,000+" on one page | logos, named quotes, dated press |
| Wise | ● entity and regulator IDs (footer) | ◐ "In Q4 2025, 77%…"; live rate has no timestamp | ● worked example that adds up (/us/compare) | ● ISO certificate linked, SOC reports under NDA | ● "From 0.23%", "1.95 USD + 1.95%" | ◐ calculator hero, dense link lists | ● "speed depends on individual circumstances" | ○ US pages carry a UK footer | Trustpilot and app-store ratings, linked |
| Plaid | ● three entities with addresses (/legal) | ◐ privacy policy dated; counts undated | ◐ three-step flow (/how-we-handle-data) | ● AES-256, TLS, user portal to delete data | ◐ "12,000+ institutions" | ○ about 15 calls to action on the home page | ◐ hedged "designed to" | ○ app and institution counts differ across pages | stat blocks with no source |
| Candid | ● EIN in every footer; leadership named (/our-team) | ● sources listed by register (/data-sources) | ◐ "cleaned, harmonized, and then coded" | ◐ policy links only | ◐ 1.9M orgs, undated | ◐ one search box in the hero | ◐ Seal of Transparency tiers (self-reported) | ○ 1.8M vs 1.9M; 200+ vs 230+ | audited financials and Form 990s (verifiable) |
| Instrumentl | ◐ founders named; no legal entity | ● "Last updated: March 30, 2026" on each grant | ◐ AI disclosed ("summarized via AI"); method not explained | ◐ SOC 2 claim; 2018 privacy policy conflicts | ◐ "Up to US $100,000"; rounded counts | ○ "Try 14 days free" about 8 times | ◐ "visit the funder's website" | ○ weekly vs daily vs continuously; 506k vs 450k | logos, G2 and Capterra badges, named quotes |
| Grants.gov | ● HHS and OMB named; .gov banner | ● exact maintenance windows with times (calendar) | ◐ filters described; no ranking logic | ◐ session timeout explains why it protects privacy | ● ET times, opportunity numbers | ● one "Search Now" | ● Forecasted / Posted / Closed / Archived; scope line on personal assistance | ◐ three blog hosts | institutional markers only, no testimonials |
| NIH RePORT | ● NIH; topic-based correction form | ● "updated weekly"; sources listed by database (/faqs) | ● linking and match scores explained (/faqs) | ◐ policy links; Login.gov | ● Application ID, PMID, UEI | ● plain, few calls to action | ● names its own gaps: "Some publications will be inadvertently linked…" | ● cadence stated the same way twice | policy documents, bulk data, API |
| Dimensions | ● Digital Science in footer | ◐ comparison dated "as of July 2025" only | ○ classification asserted, not explained | ◐ security and VPAT links | ◐ rounded counts | ○ "Request a demo" repeated, logo wall | ◐ caveats mostly about competitors | ○ 164m vs 160M+ vs 144M publications | logos, testimonials, "largest" claims |

## 3. Cross-platform trust patterns, ranked

| # | Pattern | How many | Best example | FORGE can adopt honestly? |
|---|---|---|---|---|
| P1 | Operator named, plus a plain "what we are not" scope line | 9/10 | Stripe "Stripe is not a bank" (stripe.com); Grants.gov on personal assistance (grants.gov) | **Already does.** Capstone disclaimer and "State and foundation sources are not yet searchable." Keep it in one consistent place. |
| P2 | Exact units and identifiers, and an explicit word when a value is missing | 8/10 | Stripe /pricing; Grants.gov times; RePORT identifiers | **Already does.** PAR numbers, "Up to $500,000", "Not stated". |
| P3 | Dated figures and records | 7/10 | Ramp "accurate as of" (/pricing); Instrumentl "Last updated" on each grant | **Partly.** Quotes carry the retrieved date; the header chip and the Results context line do not. Adopt. |
| P4 | Method explained, with a worked example | 7/10 | Wise /us/compare; RePORT /faqs; Mercury pricing FAQ | **Strong on Methodology, missing where claims are made.** Link each claim to its method. |
| P5 | Plain-language data handling page | 7/10 | Plaid /how-we-handle-data; Mercury /security | **Already does.** Methodology › Data and privacy. |
| P6 | Caveat attached to the claim it qualifies | 6/10 | Mercury footnotes; RePORT limits beside each data type | **Partly.** Find funding › Review stacks five notes in three styles. Use one pattern. |
| P7 | A status channel (status page or maintenance banner) | 6/10 | Grants.gov maintenance calendar and banner | **No status page exists.** The green-dot "Live" chip implies one. Replace it with a source stamp. |
| P8 | A route for corrections | 6/10 | RePORT topic-based correction form (/faqs) | **Owner decision D-21:** no contact is published; explain the authority and the course route instead. |
| P9 | Restraint in institutional tools | consistent | Grants.gov one primary action; RePORT plain | **The core finding**, see §4. |
| P10 | Borrowed proof: logos, testimonials, badges, user counts | 7 commercial sites | Stripe, Ramp, Instrumentl | **Never.** FORGE has none; inventing any is prohibited. |
| P11 | Figures that drift between pages lose trust | negative on 7/10 | Plaid, Candid, Instrumentl, Dimensions | **Already safe.** All FORGE figures come from one file (`recorded-run.js`). Keep that rule. |
| P12 | Self-critical disclosure of known gaps | 3/10, strongest on the most trusted public tool | RePORT: patent data "is incomplete" (/faqs) | **Already does**, on Methodology › Limits ("No accuracy figure has been measured yet"). Keep it visible. |

## 4. Diagnosis: why FORGE SIGNAL reads as untrustworthy

FORGE's **content** already earns trust the way NIH RePORT and Grants.gov do:
- it is bounded and self-critical about its limits;
- quotes are verbatim, each with a retrieved date;
- missing amounts say "Not stated" instead of guessing;
- eligibility is never guessed and is kept separate from fit;
- the 90-day retention is stated exactly;
- the recorded example is labelled with its date and says the researcher is fictional.

Its **frame** borrows marketing gestures:
- a 96 px hero;
- 84 px funnel figures;
- a footer logo of about 440 px with a 40–56 px tagline;
- a green "Live" dot that looks like a health check.

Commercial sites can carry that scale because they back it with proof: customers, audits, ratings. FORGE has no such proof and must not fake it. A modest, honest tool inside a confident marketing frame reads as overclaiming. The fix is to move the frame toward the institutional register and bring the provenance FORGE already has to where people make decisions.

## 5. Audit of the current site

Since b17985a, "Methodology" is the About page (about.html, "About SIGNAL"). Every Methodology fix below applies to About.

The audit was made at 06ccc6c. The evidence files named below are this repository's iteration-8 "before" captures at b17985a (the same pages; only the About rename and icons changed in between), in `docs/redesign/screenshots/loop/iteration-08-before/{1440,390}/`, harness 8773.

| ID | Rank | Evidence | Finding | Pattern | Fix (owner decisions D-19 to D-22) |
|---|---|---|---|---|---|
| T-1 | P0 | home.png, about.png (header right) | "● Live: federal, Grants.gov" (`app.js:171`). The data is a stored copy the administrator refreshes (Methodology, Retrieve step). The green dot reads as a real-time health signal with no date. | P3, P7 | Plain stamp "Source: Grants.gov (federal)", no dot (D-20). "Recorded example" stays in recorded mode. |
| T-2 | P0 | results-recorded.png (context line) | "Sources: federal (Grants.gov)" has no date. The full `provenance()` sentence ("Read from a stored copy retrieved … Confirm every date on the sponsor page.", `app.js:1311`) sits in `#provenance`, away from the table. | P3 | Move the provenance sentence into the context line under the h1, on Results and Deadlines. |
| T-3 | P1 | home.png, about.png, every full footer | Marketing-scale type: hero, figures, footer sign-off. | P9 | Hero about 56–64 px; figures about 48–56 px (one size, D-18); footer logo about 200 px; tagline Sora 400 at about 24–28 px (D-19). |
| T-4 | P1 | match-review.png | Five notes in three styles before "Find funding". | P6 | One "Before you search" notes list in one style. The privacy wording stays verbatim. |
| T-5 | P1 | home.png ("What you can rely on") | Four promises with no link to the evidence for each. | P4 | Link each to its Methodology anchor or to the recorded example. |
| T-6 | P2 | about.png (title area) | No reviewed date and no version on Methodology. | P3 | A dated "Last reviewed" line under the h1. The rubric version appears only where the run data supplies it. |
| T-7 | P2 | match-error-502.png | The app's added sentence says both "try again later" and "trying again right away is unlikely to help". | P6 | Shorten only the app's sentence (`app.js:534`); the engine's text stays verbatim. |
| T-8 | P2 | every footer, utility strip | Two © lines with different holders. | P1 | Left line becomes "FORGE SIGNAL · Federal funding · Pilot release"; "© 2026–2030 Shazia Yaqub." stays verbatim (D-22). |
| T-9 | P3 | results-detail.png | The detail panel's inner scroll cuts the evidence quote mid-sentence at 1440×900. | P4 | Panel sticky at viewport height, so the quote reads whole. |
| T-10 | P3 | none on any page | No route for corrections. | P8 | One Methodology sentence: the sponsor's page is the authority; reviewers reach the project owner through the ITOM 6216 course (D-21). No email. |

**Keep, because it already earns trust:** verbatim quotes with retrieved dates; "Not stated"; eligibility separate from fit; no percentages; the Limits section; the precise retention notice; the dated recorded-example banner with its fictional researcher; Grants.gov-style status words (Posted); opportunity numbers.

**Never add:** institution or partner logos, testimonials, user or search counts, "trusted by" lines, security or compliance badges, accuracy figures, invented contacts, or undated live-looking indicators.
