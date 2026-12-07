# FORGE SIGNAL: product architecture and UX reset (Phase 1)

**Revision 2, live data: approved 6 Dec 2026, with L1–L5 as recommended.** This revision rewrites the architecture around the verified live-data system ([PHASE0-LIVE-DATA.md](PHASE0-LIVE-DATA.md)), not the simulated experience. Implementation follows plan I (R1–R8).

**Revision 1:** approved 6 Dec 2026, with D1–D7 as recommended. Implemented in Phase 2 (`0166c8d` to `afafd68`) and checked in Phase 3 ([PHASE3.md](PHASE3.md)).

Branch `ux/phase2-architecture`. Wireframes: [`wireframes.html`](wireframes.html).

Every statement below carries one of four labels:

| Label | Meaning |
|---|---|
| **Verified** | Read in the code on this branch, seen on forge-signal-preview.vercel.app, or observed in the live search `d76818e3…` on 6 Dec 2026 |
| **Required** | Stated in `PRODUCT.md`, `docs/PRD_v0.2.md` or `docs/SIGNAL_WORKFLOW.md` |
| **Proposed** | New in this document; needs your approval |
| **Unsupported** | Asked for in the brief but not backed by the product; flagged and not designed in |

---

## Decisions for you

### Revision 3: live data only (decided 6 Dec 2026)

| # | Decision | What changed |
|---|---|---|
| L6 | The third workspace view is the **Funding brief**, copy and export only | "Funding brief" is renamed. The recipient field, the review tick and "Confirm simulated alert" are gone, and the pages no longer call `POST /api/runs/{id}/email` (the endpoint stays on the engine, unused). The brief is edited, then copied or downloaded as a .txt file. SIGNAL sends nothing. Supersedes F13's send flow and L5's label. |
| L7 | **Only live data is shown** | The simulated search (`demoRun`, `?demo=1`, `signal.demo`) and the recorded example (`?example=recorded`, `recorded-run.js`, the home page specimen and excerpts, every "Explore an example" link) are removed. A copy with no engine says "Live search is not connected at this address" and keeps the entries. `config.js` defaults to the live engine. Supersedes D7, F15, frames X1–X2 and the recorded-example parts of B2, C3, E3 and E5. The brief's section 9 allowed a labelled example; you chose to remove it. |

### Revision 2: live-data decisions (approved 6 Dec 2026, all as recommended)

| # | Decision | Recommendation | Why |
|---|---|---|---|
| L1 | Which address is the public product? | **https://forge-signal.vercel.app.** GitHub Pages redirects there (PR #27). forge-signal-preview.vercel.app stays the design-review copy. | Both addresses run live searches today, and Render allows both. One public address gives one place to send people. For it to stay current, preview-repo commits need an author that the Vercel account recognises (Phase 0, "Not verified" 1). |
| L2 | What does **Rerun search** do? The brief's product sitemap lists it. | **It opens Step 4 with the same entries and a note: "Running this search again uses one of today's searches and replaces the results in this tab."** Find funding runs it. No one-click rerun. | Every search is paid (about $0.60) and counts against the daily limits (Verified). A one-click button would spend a search without the usual review. Results are tied to the moment they were read, so "rerun" means "read the sources again", which Step 4 already does. |
| L3 | Show the names of pages that could not be read? | **Yes: list them in Data retrieval status**, by source, with each address and the error (for example `HTTP 403`). | Both live searches had 10 unread pages, shown only as a count. A count says that coverage has a gap, not where. This needs PR #27, which adds `source_failures` to the response. |
| L4 | The 15-judgment cap | **Keep it at 15.** Show how many candidates in the window were "not checked because of the limit" in Data retrieval status, not only in the funnel. | Raising it raises the cost of every search (brief: no change without approval). In the latest search, 56 candidates were left unchecked because of the limit (Verified). |
| L5 | "Copy or export" on Funding brief (P-copy, U2) | **Approve P-copy:** a "Copy draft text" button, front-end only. | It is still not built (Verified), and the brief lists it again. |

D6 is reaffirmed: the brief again names Step 3 "Funding requirements", but the step still has no requirement fields.

### Revision 1 (approved)

**Resolved 6 Dec 2026: all seven approved as recommended.** P-copy (U2) stays a proposal until it is approved on its own (now L5). **D7 is superseded:** GitHub Pages redirects to the live site (PR #27), so `live:false` copies are no longer public. They remain only for local design review.

| # | Decision | Recommendation | Why |
|---|---|---|---|
| D1 | Home page: a working search start, or a plain call to action? | **The Step 1 choice on the home page.** Three cards (A researcher · A research project · Research topics), each opening Step 2 for that type, plus the primary **Find funding** button, which opens Step 1. The current free-text box goes. | Today's box asks for research areas before the search type is confirmed, then drops you mid-flow at Step 2 (F6). The three cards are Step 1 itself, so nothing typed on the home page can be lost or repeated. A plain button alone would add a click that tells the visitor nothing. |
| D2 | **Start new search** when this tab already holds results | **Ask first**: "This replaces the results in this tab. Download the CSV first if you need them." Choices: Start new search / Keep these results. | A tab holds one search (Verified: `signal.run`). A new search silently overwrites it. |
| D3 | Keep a search after the tab closes (localStorage instead of sessionStorage)? | **No. Keep it to this tab, and say so where it matters**: Step 4, the Finished state, next to the exports, and on the "No search in this tab" page. | Entries can name a person and describe unpublished work. Leaving them in the browser after the tab closes is a privacy change, and the brief rules out implying saved searches. |
| D4 | Rename files (`match.html` → `search.html`, `review.html` → `alert-draft.html`, `calendar.html` → `deadlines.html`) | **Not now.** Fix the names people see; keep the file names. Revisit after Phase 2. | File names are invisible to most people, and the tests, Render, GitHub Pages and the preview all link to them. Renaming needs redirect stubs for no change anyone sees. |
| D5 | `settings.html` (a stub that says "Administration has moved") | **Keep it, unlinked.** It is classed Internal or restricted. | It catches old bookmarks to the admin page. Removing it is your call. |
| D6 | Step 3's name. The brief suggests "Funding requirements". | **Keep "Search criteria".** | The step holds the deadline window, the internal deadline and a display filter. It has no requirement or eligibility fields (Verified), so "Funding requirements" would promise inputs that don't exist. See U1. |
| D7 | Copies of the pages with no engine (GitHub Pages; `live:false`) | **Behave like the preview's demo**: a blank search, a simulated run, then demonstration results that are clearly labelled. | Today a static copy shows the recorded researcher's input in the search form (F2). That mixes example data with the visitor's own search. This applies when GitHub Pages is next published, not before. |

### Asked for but not supported (not designed in)

| # | From the brief | What exists | Treatment |
|---|---|---|---|
| U1 | Researchers "communicate relevant eligibility and funding requirements" | Career stage (researcher searches only) and positioning rules. No fields for institution type, award size or citizenship (Verified, `RunIn`). | Not added. Step 2 keeps career stage and rules. Eligibility is read from each announcement and shown as Eligible, Not eligible or Needs verification. |
| U2 | Funding brief "Copy or export" | An editable draft, a recipient field, a "reviewed" tickbox and a **simulated** send. No copy or export control exists (Verified). | **Proposed (P-copy)**: a "Copy draft text" button, front-end only. Needs your approval. Without it, the draft can still be selected and copied by hand. |
| U3 | Returning users "access existing results" | Results last only while the tab is open. There are no accounts and no server-side lookup of a run for the visitor (Verified). | Journey D ends with clear recovery, not retrieval. |
| U4 | Researcher lookup | The backend has `/api/pi/search` and `/api/pi/{id}/expertise`. No page calls them (Verified). | Left out. The name is a label only ("SIGNAL does not look the name up", Verified). |
| U5 | Separate journeys for faculty and administrators | PRD v0.2 has one public visitor role and one administrator (Required). | One shared experience. The journeys differ only in what each person does with the results. |

---

## A. Product experience brief

**What it is.** FORGE SIGNAL searches current funding announcements for a researcher, a research project or a set of topics. It returns a short list of opportunities rated for fit. Each rating quotes the announcement sentence it rests on, word for word, so a person can check it before acting (Required, PRODUCT.md). Nothing is sent or submitted by the system (Required).

**Who it is for.**
- **Faculty researchers.** They want funding that fits their own established research or a specific project.
- **Research administrators** (research development staff in SMU's research office, Required). They screen announcements for faculty, then defend a short list to faculty and leadership.
- **Reviewers and technical evaluators** (secondary: capstone reviewers and IT). They read the method and the technical documentation. That material sits in the footer and in How it works, never in the search path.

**The model the experience follows:** Discover → Describe → Find → Evaluate → Act.

| Stage | Where | What the person does |
|---|---|---|
| Discover | Home, How it works, About, Explore an example | Learns what SIGNAL does and what it does not |
| Describe | Guided search, Steps 1–4 | Says who or what the funding is for, and the deadline window |
| Find | Searching → Finished | Waits about 1.5 to 2.5 minutes (Verified, 137 s in the latest search), plus up to about 50 s if the server was asleep. The search reads three sources live. |
| Evaluate | Results (list and detail), with evidence and eligibility | Decides which results deserve attention, and checks each claim against its quote |
| Act | Official announcement, Deadlines, Funding brief, exports | Opens the source, plans around the internal deadline, drafts an alert, shares the list |

**The experience in one line.** One product with three densities:
- **Marketing** is calm and editorial.
- **Search** is a focused conversation, one question at a time.
- **Workspace** is dense and precise.

They share one header logic, one set of names and one footer. Results, Deadlines and Funding brief are three views of **one search**.

**Data authenticity** (revision 2). Each screen shows exactly one kind of data, and says which:
- **Your search** was read live, when you searched:
  - Grants.gov: the list, then the full text of each announcement in your window;
  - the office's funder list;
  - Texas state pages found by Claude's web search.
- **The recorded example** is a real search from 25 Nov 2026, reached only from its address and labelled with its date.
- **Nothing else.** A failed search shows why it failed and keeps your entries. It never shows stored or invented results in their place. Simulated searches exist only in local design-review copies.

---

## B. Actual versus proposed sitemap

### B0. Where it runs (Verified, Phase 0)

| Address | Serves | Searches | Notes |
|---|---|---|---|
| https://forge-signal.onrender.com | FastAPI: the API, the model key, access codes, limits, the run log | Live | Free plan: sleeps when idle. Deploys are manual from `latest/main-2026-11-29`. CORS allows exactly the two Vercel origins below. |
| https://forge-signal.vercel.app | Static pages, `{live: true, api: Render}` | Live | Proposed public address (L1). One commit behind the preview until the commit-author block is fixed. |
| https://forge-signal-preview.vercel.app | The same pages | Live | Design-review copy; carried the Phase 0 search |
| syaqubsmu.github.io/Forge | Today: the simulated build. After PR #27: redirect pages. | None after the merge | Every path redirects to the same path on forge-signal.vercel.app |
| Local `live:false` copies | Demonstration (D7) | Simulated, labelled | Design review only; never a public address |

The endpoint inventory is in [PHASE0-LIVE-DATA.md](PHASE0-LIVE-DATA.md#endpoint-inventory-backendappmainpy).

### B1. Every route that exists today (Verified)

| Route | Today | Issues (critique) | Proposed role | Class |
|---|---|---|---|---|
| `index.html` | Home: hero with a free-text search start, an animated example, "How one search narrowed to seven", "What you can rely on" | F2, F6, F19, F20, F27 | Home: value, the Step 1 cards (D1), Explore an example, demonstration, method overview, trust, use cases for both audiences, final call to action | Refine |
| `how-it-works.html` | How a search works · How fit is rated · Evidence and eligibility · What people decide | F10, F28 | Method for every reader: search inputs, sources, screening, fit, evidence. The single home of the method. | Refine |
| `about.html` | What it does · Limits · Data and privacy · Pilot status · Documentation | F10, F21, F28 | Project context, audience, scope and limits, Privacy and data, pilot status. Method content moves to How it works. | Refine |
| `technical.html` | "Technical documentation for reviewers", 12 numbered sections | F3, F9, F10, F15 | Technical documentation: architecture, data sources, method (links to How it works), evaluation (§9 Testing and evidence), supporting documents (§12) | Refine |
| `match.html#type…#review` | Guided search, Steps 1–4, plus the searching, finished and error states in the same page | F2, F6, F11, F20, F22, F25 | Guided search inside the search shell | Refine |
| `results.html` | Results workspace: tally, filters, table, detail panel | F7, F8, F13, F26 | Results view of the current search | Refine |
| `calendar.html` | Deadlines | F8, F18 | Deadlines view of the current search | Keep (shell changes only) |
| `review.html` | Funding brief | F8, F14, F23 | Funding brief view of the current search | Refine (names) |
| `results.html?example=recorded` (and the same on `calendar.html` and `review.html`) | The recorded example, by address only. `signal.mode` was removed in Phase 2 step 2 (`2bd31da`), and the example left a live run and draft unchanged (Phase 0). | F1, F5, F12, F16, F19 (resolved) | The recorded example workspace | Keep |
| `?demo=1` | Only when `live:false`. Unreachable on every public address (Verified: with `live:true`, `DEMO` is false). | none | Local design review only (D7, superseded for public copies) | Internal or restricted |
| `settings.html` | Stub: "Administration has moved" | orphan | Unlinked stub (D5) | Internal or restricted |
| `admin/` | Administration. The API requires `ADMIN_TOKEN` on every `/api/admin/*` call (Verified, `backend/app/main.py:177`). | F24 | Never linked from public pages. The page is useless without the token, and hiding the link is not what protects it. | Internal or restricted |
| `/api/runs`, `/api/runs/{id}/calendar(.ics/.xlsx)`, `/api/runs/{id}/email`, `/api/access/check`, `/api/notice` | Public API that the pages use | none | Unchanged backend contract | Keep |
| `/api/pi/*` | Researcher lookup, not used by any page | U4 | Out of scope | Internal or restricted |
| `app/`, `components/`, `lib/` (Next.js "forge-website") | A separate FORGE marketing site in the same repository | none | Not part of SIGNAL; untouched | Out of scope |

### B2. Target architecture, reconciled against what exists (revision 2)

Each line names the brief's destination, then where it lives. **Exists** means it is already shipped (Phase 2). **Rename** means a heading change only. **Proposed** means new work, listed in section I. No page is duplicated: each brief destination maps to a section of an existing page.

```
FORGE SIGNAL
├── Home                                   index.html
│   ├── Value proposition                  exists
│   ├── Find funding + Step 1 cards        exists (D1)
│   ├── Explore an example                 exists
│   ├── Product demonstration              exists: the recorded run, labelled "The recorded example … Not live."
│   ├── How it works                       exists ("How one search narrowed to seven", recorded counts, labelled)
│   ├── Evidence and trust                 exists ("What you can rely on"). Proposed: one line that searches read live sources
│   └── Researcher and administrator uses  exists
├── How it works                           how-it-works.html
│   ├── Search inputs                      exists
│   ├── Live funding sources               Rename "Funding sources". Proposed: when each source is read, and that some pages may not be
│   ├── Screening methodology              Rename "How a search works"
│   ├── Relevance evaluation               Rename "How fit is rated"
│   └── Evidence verification              Rename "Evidence and eligibility"; keeps "What people decide" as its close
├── About                                  about.html
│   ├── Project context                    exists ("What it does")
│   ├── Intended audience                  exists
│   ├── Scope and limitations              exists ("Limits")
│   ├── Privacy and data                   exists
│   └── Pilot status                       exists (kept; not in the brief, but Required by the PRD)
└── Technical documentation                technical.html (12 numbered sections, regrouped under five headings)
    ├── System architecture                §1 Summary and data flow · §2 Components
    ├── Live data pipeline                 §3 How a search works. Proposed: Render ↔ Vercel, CORS, cold start, provenance fields
    ├── Data sources                       §1, §3: all three sources (F3)
    ├── Evaluation methodology             §4 Prompt · §5 Rubric · §9 Testing and evidence
    └── Technical limitations              §8 AI-specific risks. Proposed: judgment cap, undated listings, unread pages, tab-only results

Find funding                               match.html
├── Guided search
│   ├── 1. Search intent                   #type     "Search type" (glossary)
│   ├── 2. Research details                #details
│   ├── 3. Funding requirements            #criteria "Search criteria" (D6, reaffirmed)
│   └── 4. Review search                   #review
└── Live search processing                 the same page
    ├── Submission                         Find funding → POST /api/runs (access code checked first, free)
    ├── Processing                         Searching: real elapsed time, cold-start note
    └── Completion or recovery             Finished (sources read, coverage, Run ID) | Could not run (cause, entries kept)

Search workspace (one search, one Run ID)  results.html · calendar.html · review.html
├── Results
│   ├── Search summary                     context line + "N rated of M read in full"
│   ├── Data retrieval status              Proposed panel (F10a): the "About these results" disclosure becomes this
│   ├── Funding opportunities              the list
│   ├── Opportunity details                the detail panel or dialog
│   ├── Supporting evidence                "From the announcement", quoted word for word
│   ├── Eligibility and uncertainty        the eligibility badge, "Check before applying", "Not stated"
│   ├── Official funding announcement      the detail's primary action
│   └── Export                             Download CSV
├── Deadlines
│   ├── Upcoming deadlines                 exists
│   └── Calendar export                    .xlsx, .ics (live searches)
├── Funding brief
│   ├── Opportunity summary                exists (the High and Medium results)
│   └── Copy or export                     Ways to share this list (exists) + Copy draft text (L5)
├── Edit search                            → Step 4, entries kept
├── Rerun search                           → Step 4, entries kept, with the cost note (L2)
└── Start new search                       → asks first (D2) → Step 1

Explore an example (recorded workspace)    ?example=recorded on every workspace page: exists, isolated (Verified)

Internal: admin/, settings.html, /api/admin/*   never in public navigation; the API requires ADMIN_TOKEN
```

---

## C. User flows

### C1. Faculty researcher

```mermaid
flowchart TD
  A[Arrive on Home] --> B{Understands what SIGNAL does?}
  B -- Not yet --> HW[How it works] --> B
  B -- Wants proof first --> EX[[Explore an example: see flow C3]] --> F
  B -- Yes --> F[Find funding or a Step 1 card]
  F --> S1["Step 1: Search type"]
  S1 -->|A researcher| S2R["Step 2: name, research areas, career stage, rules"]
  S1 -->|A research project| S2P["Step 2: project description"]
  S1 -->|Research topics| S2T["Step 2: topics"]
  S2R & S2P & S2T --> V2{Entries valid?}
  V2 -- No --> E2["Inline errors and 'N fields need attention'"] --> V2
  V2 -- Yes --> S3["Step 3: Search criteria (deadline window)"]
  S3 --> S4["Step 4: Review search"]
  S4 -->|Edit a group| S2R
  S4 --> AC{Access code required?}
  AC -- Yes --> CODE[Enter code] --> GO
  AC -- No --> GO[Find funding]
  GO --> RUN["Searching: real elapsed time, about 1.5-2.5 min; cold-start note"]
  RUN --> OUT{Outcome}
  OUT -- Finished --> FIN["Finished: N rated, sources read, coverage, Run ID"] --> RES[Results]
  OUT -- Limit or paused --> ERR1["Could not run: reason, and Explore an example"]
  OUT -- Nothing rated --> ERR2["Results empty: Edit search"]
  OUT -- Stopped or server unreachable --> ERR3["Could not run: entries kept, no results shown; Try again or Edit search"]
  ERR3 --> S4
  ERR2 --> S4
  RES --> RS["Data retrieval status: what was read, when, what could not be"]
  RES --> DET["Result detail: why it fits, eligibility, evidence"]
  DET --> Q{Eligible?}
  Q -- Needs verification --> OFF[Official announcement]
  Q -- Eligible --> DL[Deadlines]
  DL --> OFF
  OFF --> END(["Decides whether to apply, and contacts research development"])
```

### C2. Research administrator

```mermaid
flowchart TD
  A[Home] --> F[Find funding]
  F --> S1{"Step 1: On whose behalf?"}
  S1 -->|One faculty member| S2R["Step 2: researcher's name and areas, in their own words"]
  S1 -->|A new call against a project| S2P["Step 2: project description"]
  S1 -->|Scanning a theme| S2T["Step 2: topics"]
  S2R & S2P & S2T --> S3["Step 3: window, internal deadline, show results rated"]
  S3 --> S4["Step 4: Review search"] --> GO[Find funding]
  GO --> RUN[Searching] --> OUT{Outcome}
  OUT -- Could not run --> REC["Reason, Run ID if any, retry or Explore an example"]
  OUT -- Finished --> RES[Results]
  RES --> FIL["Filter by fit, eligibility, status, sponsor; j/k through the list"]
  FIL --> DET["Detail: quote, SIGNAL's reading, not stated, needs verification"]
  RES --> RS["Data retrieval status: unread pages by source (L3), not checked because of the limit (L4)"]
  DET --> SA{"Check Set aside and the rule behind each?"}
  SA --> DL["Deadlines: closer than your internal deadline"]
  DL --> X1["Download .xlsx or add .ics (live searches)"]
  DL --> AD[Funding brief]
  AD --> ED["Edit the draft, recipient, tick 'I have reviewed this draft'"]
  ED --> SEND["Confirm simulated alert: nothing is sent"]
  RES --> CSV[Download CSV of the shown results]
  SEND & CSV & X1 --> END([Shares the short list with faculty or leadership])
  RES -->|Wrong input| EDIT[Edit search] --> S4
  RES -->|"Coverage gap or new day"| RR["Rerun search: Step 4, same entries, uses a search (L2)"] --> S4
  RES -->|Next faculty member| NEW{"Start new search: replaces these results?"}
  NEW -- Keep --> RES
  NEW -- Replace --> S1
```

### C3. First-time evaluator

```mermaid
flowchart TD
  A[Home] --> X[Explore an example]
  X --> R["Recorded example: Results, with the strip 'Recorded example, not your search'"]
  R --> D[Open a result: quote, reading, eligibility]
  D --> DL[Deadlines, example] --> AD[Funding brief, example]
  R --> IN["View original search inputs (read-only panel)"]
  AD --> Q{Ready to try?}
  R --> Q
  Q -- Yes --> OWN["Start your own search: Step 1, blank or your earlier draft"]
  Q -- Wants method --> HW[How it works] --> TD[Technical documentation]
  OWN --> S([Flow C1 or C2 from Step 1])
```

### C4. Returning user

```mermaid
flowchart TD
  A[Returns to SIGNAL] --> T{Same tab still open?}
  T -- Yes, search finished --> H["Header shows Results"] --> RES[Results, where they left off] --> E{Edit or continue?}
  E -- Continue --> EV[Evaluate, Deadlines, Funding brief]
  E -- Edit --> S4[Step 4 with entries kept] --> RUN[New search replaces the old one]
  T -- Yes, mid-search draft --> FF[Find funding] --> STEP[Returns to the step reached, entries kept]
  T -- No, the tab was closed --> NONE["Results page: 'No search in this tab'. Results last only while the tab is open. Downloads you saved still work."]
  NONE --> F[Find funding] --> S1[Step 1, blank]
  NONE --> X[Explore an example]
```

---

## D. Navigation specification

There are three shells, one footer, and one name per destination. **Proposed** throughout unless marked.

### D1. Marketing header: Home, How it works, About, Technical documentation

`[Logo → Home]  How it works · About · [Results]  ……  [Find funding]`

- **Results** appears only when this tab holds a finished search (`signal.run`) or a demonstration (`signal.demo`). It goes to that search's Results.
- **Find funding** is the one filled button. It opens `match.html` at the step you reached, or at Step 1.
- The current page is marked once (`aria-current="page"`). The logo is never marked.
- **Mobile:** logo · Find funding · Menu (How it works, About, Results).
- **Removed:** "Open SIGNAL" (F6) and the header "About SIGNAL" (F17).

### D2. Guided search shell: `match.html`

`[Logo → Home]  Find funding  ……  [Exit search]`
`Step 1 Search type · 2 Research details · 3 Search criteria · 4 Review search` (progress)
`[Back]  status message  [Continue]`, and on Step 4: `[Find funding]`

- No marketing links in the header. **Exit search** goes to Home, and the step bar says "Your entries stay in this tab". Exiting discards nothing, so no warning is needed (Verified: the draft is kept in `signal.draft`).
- **Start over** (a text button on Step 4) clears the draft and asks first. It is the only control that discards entries.
- The **progress** list marks the current step with `aria-current="step"`. Steps already reached are links; later steps are not.
- **Contextual help:** each step's "why" and "next" lines (Verified, `GUIDE`). On Steps 1 and 2, How it works opens in a new tab with a note saying so.
- **Results** shows in this header only while a finished search exists, labelled "Your results", so it can be reached without leaving the flow.
- **While searching** the shell stays and the steps lock. **Stop waiting** is the only control.
- **Mobile:** the progress becomes "Step 2 of 4 · Research details" with a thin bar. Back and Continue stay fixed to the bottom.

### D3. Workspace shell: Results, Deadlines, Funding brief

```
[Logo → Home]  Results for Dr. Sample Researcher · next 3 months · read 6 Dec 2026, 8:43 PM ……  [Edit search] [Rerun search] [Start new search] [How it works ↗]
Results (7) · Deadlines · Funding brief                                                              [view's export]
```

- **The context line** names the search: a researcher's name, "Project: first 60 characters", or "Topics: …". It adds the deadline window and the date read. It is the same on all three views.
- **The view tabs** carry the only active state. The marketing header's Results link is not shown here (fixes F8).
- **Edit search** goes to Step 4 with entries kept. **Rerun search** goes to Step 4 with entries kept and the cost note (L2). **Start new search** asks first (D2).
- **Each view shows its own exports** next to the tabs:
  - Results: **Download CSV** (shown rows).
  - Deadlines: **.xlsx** and **.ics** (live searches only).
  - Funding brief: **Copy draft text** (P-copy, if approved).
  - The Run ID and "Results last only while this tab is open" sit beside the exports on **all three views** (F13). Revision 2: Deadlines and Funding brief don't show the Run ID yet (Verified, Phase 0).
- **Help:** "How it works" opens the method in a new tab.
- **Mobile:**
  - Logo · context truncated to one line · menu (Edit search, Rerun search, Start new search, How it works).
  - The view tabs stay as one row.
  - The detail opens full screen, with "Back to results" and Previous / Next.
- **Recorded example:** the same shell. The context line reads "Recorded example · Dr. Sample Researcher (fictional) · 25 Nov 2026". It carries a strip, "Recorded example, not your search", with **View original search inputs** and **Start your own search**. Edit search and Start new search are not shown.

### D4. Footer: the same on every public page

Find funding · Explore an example · How it works · About · Privacy and data · Technical documentation · © 2026–2030 Shazia Yaqub. Admin is never linked.

### D5. What appears on every route, by state

✓ shown · – absent · E = example variant

Revision 2: the "Demo results" column applies only to local `live:false` copies; no public address shows it.

| Element | Home / How / About / Technical | Search, no run | Search, run exists | Searching | Results / Deadlines / Funding brief | Example workspace | Demo results (local only) |
|---|---|---|---|---|---|---|---|
| Marketing header | ✓ | – | – | – | – | – | – |
| Header **Results** link | only if a run or demo exists | – | ✓ "Your results" | – | – | – | – |
| Search shell and progress | – | ✓ | ✓ | ✓ (locked) | – | – | – |
| Workspace shell and view tabs | – | – | – | – | ✓ | ✓ E | ✓ |
| Context line | – | – | – | – | your search | the recorded search | "Demonstration · your label" |
| Edit search / Start new search | – | – | – | – | ✓ | – | ✓ (back to your entries) |
| Example strip | – | – | – | – | – | ✓ | demonstration banner |
| Footer | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ | ✓ |

---

## E. State model

### E1. The stores (Verified)

| Store | Where | Written by | Read by | Life |
|---|---|---|---|---|
| Draft (`signal.draft`) | sessionStorage | Home Step 1 cards, every step | the search page | this tab |
| Step reached | URL hash `#type…#review` (pushState) | the search page | Back, Forward, refresh | this tab's history |
| Current search (`signal.run`) | sessionStorage: `{input, response, savedAt}`, about 30 KB for 9 results | `liveRun` on success only (Verified: a failed search writes nothing) | Results, Deadlines, Funding brief, the header Results link | this tab |
| The run on the server | Render's run log, keyed by `run_id` | `POST /api/runs` | `GET /api/runs/{id}/calendar(.ics/.xlsx)`; the administrator | 90 days, then archived (Required) |
| Access code (`signal.code`) | sessionStorage, else memory | Step 4 access card | `X-Access-Code` header only | this tab |
| Demonstration (`signal.demo`) | sessionStorage, plus the `?demo=1` address | `demoRun`, only when `live:false` | demo results | this tab; never on a public address |
| ~~Recorded mode (`signal.mode`)~~ | removed in Phase 2 step 2 (`2bd31da`) | | | |
| Recorded run | `recorded-run.js` (`window.MOCK`) | build time | example pages | static |

### E2. The model (Proposed)

```mermaid
stateDiagram-v2
  [*] --> Browsing
  Browsing --> Drafting: Find funding / Step 1 card
  state Drafting {
    [*] --> Type
    Type --> Details: Continue
    Details --> Criteria: Continue (valid)
    Criteria --> Review: Continue
    Review --> Details: Edit group
    Details --> Type: Back
  }
  Drafting --> Browsing: Exit search (draft kept)
  Drafting --> Searching: Find funding
  Searching --> CouldNotRun: error / limit / stopped
  CouldNotRun --> Drafting: Edit search / Try again
  Searching --> HasSearch: finished (signal.run written)
  state HasSearch {
    [*] --> Results
    Results --> Detail: open a result
    Detail --> Results: Back to results
    Results --> Deadlines
    Deadlines --> AlertDraft
    AlertDraft --> Results
  }
  HasSearch --> Drafting: Edit search (entries kept)
  HasSearch --> Drafting: Start new search (asks, then clears)
  HasSearch --> Browsing: logo / How it works / About
  Browsing --> HasSearch: header Results
  state Example {
    [*] --> ExResults
    ExResults --> ExDeadlines
    ExDeadlines --> ExAlert
    ExResults --> ExInputs: View original search inputs
  }
  Browsing --> Example: ?example=recorded
  Example --> Browsing: leave (nothing written)
  Example --> Drafting: Start your own search (your draft, untouched)
  HasSearch --> [*]: tab closed (draft and search gone)
```

### E3. Isolation rules (Proposed)

1. **The example is an address, never a mode.** Every example page is reached only through `?example=recorded`, and that parameter is carried on the example's own tab links. Nothing is written to sessionStorage, so `signal.mode` is deleted. This is the rule the preview's demo mode already follows (Verified, `carryState`). It fixes F1, F12 and F16.
2. **The example never touches your draft or your search.** It does not read, write or replace `signal.draft` or `signal.run`. `match.html` always shows your own form. The example's input moves to a read-only panel inside the example workspace (fixes F2).
3. **Three kinds of data, three labels, never mixed on one screen:**
   - a live search: your context line;
   - the recorded example: the strip "Recorded example, not your search";
   - a demonstration: the banner "Demonstration results, not generated from your entries".
4. **Back, Forward, refresh and direct links:**
   - Steps live in the hash (Verified). A direct link to a later step opens the first incomplete step (Verified).
   - A workspace page opened without a search shows "No search in this tab" (Verified, `noRun`).
   - An example link opens the example whatever the tab holds.
   - Refresh keeps everything, because sessionStorage survives a reload.
   - **Proposed:** the open result goes in the hash (`#r=<number>`), so refresh and Back keep the detail open.
5. **Where tab-only storage is disclosed:**
   - the search sidebar (Verified: "Your entries are kept in this browser tab until you close it");
   - Step 4 (Proposed);
   - the Finished state (Proposed);
   - beside the exports (Proposed, F13);
   - the "No search in this tab" page (Proposed wording in C4).
6. **No new persistence or backend changes** (D3).

---

### E4. The live search lifecycle (Verified, Phase 0; revision 2)

```mermaid
sequenceDiagram
  participant B as Browser (Vercel page)
  participant R as Render API
  participant G as Grants.gov
  participant F as Funder list pages
  participant C as Claude (web search + judgments)
  B->>R: GET /api/health (on load; wakes a sleeping instance)
  B->>R: GET /api/access/check (Step 4: is a code needed?)
  B->>R: POST /api/runs {input_type, input_text, profile, options} + X-Access-Code
  Note over R: limits checked first (429 hourly, 503 daily and public caps)
  R->>G: list posted opportunities (cached up to 15 min)
  R->>G: full text of each in the window
  R->>F: read each funder page
  R->>C: Texas web search (texas.gov, txdot.gov)
  Note over R: BM25 ranks candidates; the top 15 go to judging
  R->>C: 15 judgments, quotes checked word for word
  R-->>B: {run_id, results, counters, source, retrieved_at, notice} + source_failures and grants_gov_listed_at after PR #27
  Note over B: saved to signal.run; Results, Deadlines and Funding brief render from it
  B->>R: GET /api/runs/{id}/calendar (Deadlines, Funding brief, exports)
```

**What each response field drives on screen:**

| Field | Shown as | Where |
|---|---|---|
| `run_id` | "Run ID …", to quote to the administrator | Finished, Results; Deadlines and Funding brief (to add) |
| `retrieved_at` | "Search finished <date, time>" | Finished, Data retrieval status, context line |
| `source.grants_gov_listed_at` (PR #27) | "Grants.gov list read <time>"; until the field arrives, "in the 15 minutes before the search" | Data retrieval status |
| `source.grants_gov`, `funder_list`, `texas_search` | One line per source: read, the count, or "did not complete" | Data retrieval status |
| `counters.opportunities_listed / in_horizon / details_fetched / judged / not_judged_due_to_cap / no_term_overlap` | The funnel: 784 listed → 254 in window → 15 checked → 9 rated | Data retrieval status, E2 |
| `counters.source_failures` + `source_failures[]` (PR #27) | "Coverage may be incomplete: N pages could not be read", then each address with its error (L3) | Finished, Data retrieval status |
| `counters.cost_usd`, tokens | Not shown to visitors; the run log and administration only | — |
| `results[].citations[]` | "From the announcement", quoted word for word | Detail |

### E5. Authenticity rules (Required by the brief; revision 2)

1. **Live by default.** On a public address `live` is true, so nothing reaches `demoRun`, `?demo=1` or `signal.demo`.
2. **Failure never fabricates.** Every non-200 response and network failure ends in "Could not run": the cause, entries kept, `signal.run` untouched. It offers Try again or Edit search, and Explore an example only as a link (Verified, Phase 0).
3. **The example never overrides.** `?example=recorded` reads `recorded-run.js` only. It never reads or writes `signal.draft` or `signal.run` (Verified, Phase 0).
4. **Timestamps are honest.** "Search finished" comes from the server's `retrieved_at`. The Grants.gov list time is shown only when the server reports it. No date is made up in the browser.
5. **Coverage gaps are stated.** If any source failed or any page could not be read, the Finished panel, Results and Deadlines say so in words (Verified, `coverageGaps`).
6. **No secrets in the browser.** The pages hold only the API address. The model key stays on Render (Verified: grep of the served files).
7. **Limits stay on the server.** The pages show the server's limit messages and never count or bypass limits themselves.

---

## F. Screen specifications

Fields per screen:
- **Obj:** objective
- **Entry**
- **Primary:** primary information
- **Second.:** secondary information
- **Action:** primary action
- **Other:** secondary actions
- **Exit**
- **Comp.:** components
- **Data**
- **States**
- **Desk/Mob:** desktop and mobile behaviour
- **A11y**
- **Outcome**

The **Frame** reference points to `wireframes.html`.

### F1. Home (`index.html`), Frame H
- **Obj:** In the first viewport, answer what SIGNAL does, who it is for, why to trust it and how to start.
- **Entry:** direct; the footer and logo from any page.
- **Primary:** h1 "Find funding that fits your research." Lead: "Discover funding opportunities that fit your research and see why, with evidence you can verify." This is proposed copy, not final.
- **Second.:**
  - the scope sentence (`data-scope`, Verified);
  - the product demonstration;
  - "How one search narrowed to seven";
  - "What you can rely on";
  - two columns, "For researchers" and "For research administrators";
  - a final call to action.
- **Action:** **Find funding**.
- **Other:** the Step 1 cards (D1); **Explore an example**.
- **Exit:** search Step 1 or 2; the example; How it works.
- **Comp.:** marketing header, hero, three choice cards, the demonstration figure, a narrowing figure, principle rows, use-case columns, call-to-action band, footer.
- **Data:** `recorded-run.js` counts (787 → 253 → 15 → 7, Verified) for the figures.
- **States:** the default; "Results" in the header when a search exists; reduced motion shows the demonstration already finished (Verified).
- **Desk/Mob:**
  - Desktop: text left, demonstration right.
  - Mobile: text, then the cards stacked, then the demonstration below the fold.
- **A11y:** one h1. The cards are links with their full name. The demonstration has a text alternative and is never the only carrier of meaning.
- **Outcome:** the visitor starts a search or opens the example within one screen.

### F2. How it works, Frame W
- **Obj:** explain the method once, for every reader.
- **Entry:** marketing header; workspace help; the search's help links.
- **Primary:** the five sections in order: Search inputs, Funding sources, Screening, Fit rating, Evidence and eligibility.
- **Second.:** What people decide; a link to Technical documentation.
- **Action:** **Find funding** (end of page).
- **Other:** Explore an example; the on-page contents.
- **Exit:** search; example; Technical documentation.
- **Comp.:** on-page contents, prose capped at 72ch (F28), the fit table, the shown-as table.
- **Data:** the rubric labels (`rubrics/default.json`, via the page copy).
- **States:** static.
- **Desk/Mob:** contents in a side column on desktop; a top disclosure on mobile.
- **A11y:** headings in order; the tables have headers.
- **Outcome:** the reader knows what is checked and what a person still decides.

### F3. About, Frame A
- **Obj:** context, audience, limits, privacy and status.
- **Entry:** marketing header; footer.
- **Primary:** Project context; Intended audience; Scope and limitations.
- **Second.:** Privacy and data (the one name, F21); Pilot status; the disclaimer (Required, unchanged).
- **Action:** **Find funding**.
- **Other:** How it works; Technical documentation.
- **Exit:** as How it works.
- **Comp.:** the same document layout as How it works.
- **Data:** none.
- **States:** static.
- **Desk/Mob:** as F2.
- **A11y:** as F2.
- **Outcome:** the visitor trusts the limits before entering anything.

### F4. Technical documentation, Frame T
- **Obj:** give reviewers the architecture, data, method, evaluation and documents.
- **Entry:** footer; the end of How it works (F9).
- **Primary:** h1 "Technical documentation", with the note "for capstone and IT reviewers" (F15). Twelve sections, regrouped under the five headings in B2.
- **Second.:** the Print button (Verified).
- **Action:** none; it is a reading page. Print is secondary.
- **Other:** links to How it works for the method (F10).
- **Exit:** footer.
- **Comp.:** document layout with numbered contents.
- **Data:** static copy; §1 and §3 name all three sources (F3).
- **States:** static; print.
- **Desk/Mob:** contents beside the text on desktop; stacked on mobile.
- **A11y:** numbered headings; tables with captions.
- **Outcome:** reviewers find what they need without entering the search path.

### F5. Search Step 1, Search type, Frame S1
- **Obj:** choose what the funding is for.
- **Entry:** Find funding; a Home card (skips to Step 2 with the type set); Exit search and come back.
- **Primary:** "What are you seeking funding for?" plus three options with descriptions (Verified copy).
- **Second.:** why it matters ("It decides what announcements are compared against", Verified).
- **Action:** **Continue**.
- **Other:** Exit search.
- **Exit:** Step 2.
- **Comp.:** search shell, progress, radio cards, step bar.
- **Data:** writes `signal.draft.mode`.
- **States:** none selected (Continue shows "Choose a search type"); selected.
- **Desk/Mob:** a centred column about 640px wide; the cards stack on mobile.
- **A11y:** a fieldset with a legend; the radios are reachable by arrow keys; the error is linked to the group.
- **Outcome:** a type is set.

### F6. Search Step 2, Research details, Frames S2a, S2b, S2c
- **Obj:** describe the researcher, project or topics, in the person's own words.
- **Entry:** Step 1; Edit on Step 4; a Home card.
- **Primary:**
  - **A researcher:** Researcher name; Established research areas (one per line; 40 lines × 300 characters); Career stage (Not stated / Established / Early career); Positioning rules (optional; 20 × 600).
  - **A research project:** Project description (4,000 characters, live counter).
  - **Research topics:** Topics, comma-separated.
  - All Verified.
- **Second.:** each field's hint, for example "SIGNAL does not look the name up" (Verified). "Required" and "optional" are marked on every field.
- **Action:** **Continue**.
- **Other:** Back; Exit search.
- **Exit:** Step 3.
- **Comp.:** text fields, textareas with counters, a segmented control.
- **Data:** writes the draft. The fields map to `RunIn.input_text` and `profile.lanes / career_stage / positioning_rules` (Verified). No field is added (U1).
- **States:**
  - empty;
  - pre-filled from a Home card;
  - inline errors and the bar message "N fields need attention" (Verified);
  - at or over a limit.
  - **Fix F22:** the researcher fields start empty on every site, not with Alvarez values.
- **Desk/Mob:** one column. The research-areas box is 5 lines on desktop and 6 on mobile.
- **A11y:** labels; hints and errors joined with `aria-describedby`; focus goes to the first error; the counter is announced politely.
- **Outcome:** valid details that are the person's own.

### F7. Search Step 3, Search criteria, Frame S3
- **Obj:** set the deadline window, or keep the defaults.
- **Entry:** Step 2; Edit on Step 4.
- **Primary:** Deadline window: 3, 6 or 12 months, with 3 months pre-selected (Verified).
- **Second.:**
  - the sources sentence (the **only** place the scope sentence appears on the search page, F25);
  - Advanced criteria, collapsed: Internal deadline (14, 30 or 45 days); Show results rated (High only / Medium and above / All, "changes what the results page shows, not what is searched", Verified).
- **Action:** **Continue**.
- **Other:** Back.
- **Exit:** Step 4.
- **Comp.:** segmented control, a fact line, a disclosure.
- **Data:** `options.horizon_months`, `lead_time_days`; the display filter stays in the browser.
- **States:** defaults in use (the disclosure says "defaults in use"); changed.
- **Desk/Mob:** the same column.
- **A11y:** a fieldset with a legend; the disclosure is a native `details` element.
- **Outcome:** the window is set.

### F8. Search Step 4, Review search, Frame S4
- **Obj:** check everything, then search.
- **Entry:** Step 3; Edit search from the workspace; Try again after an error.
- **Primary:** "Ready to find funding?" Then the entries grouped by step, each group with an **Edit** button (Verified).
- **Second.:**
  - the access-code card, only when codes are required (Verified states: code needed, not accepted, expired, no searches left);
  - "Before you search": logged for 90 days (live only), public information only, takes one to two minutes, keep the tab open, nothing is sent.
  - Add: "Your entries and results stay in this tab only" (D3).
- **Action:** **Find funding**.
- **Other:** Back; Edit per group; Start over (asks first); Exit search.
- **Exit:** Searching.
- **Comp.:** summary list, access card, notice list.
- **Data:** the whole draft; `/api/access/check`.
- **States:** ready; code required; code error; a daily-limit notice before submitting (the public limit, Verified).
- **Desk/Mob:** the same column; the access card sits in full width.
- **A11y:** each Edit button names its group ("Edit research details"); the notices are a labelled group.
- **Outcome:** a submitted search.

### F9. Searching, Finished, Could not run (search page), Frames P1, P2, P3
- **Obj:** show what is happening, honestly, and what to do next.
- **Entry:** Find funding on Step 4.
- **Primary:**
  - **Searching:** "Searching", the real elapsed time, and what the server is doing in one sentence. There is no progress bar, because the server does not report steps (Verified copy).
  - **Finished:** "Search finished: N funding opportunities rated." Then "Read for this search: Grants.gov, the office's funder list and a Texas state web search." Then the coverage sentence when there is a gap, and the Run ID (Verified, Phase 0).
  - **Could not run:** a heading per cause (Verified: request too large, limit reached, nothing could be rated, live searches paused, service not available, you stopped waiting, the server could not be reached).
- **Second.:**
  - the wake-up note after a quiet period (Verified). On the free plan, a sleeping server adds up to about 50 s before the search starts;
  - after 60 seconds, the offer "See the recorded example" (Verified);
  - the Run ID when one exists.
- **Action:**
  - Searching: none. **Stop waiting** is secondary.
  - Finished: **See results** (renamed from "Review the results", so "Review" stays with Step 4).
  - Could not run: **Try again**, or **Edit search** when the input is at fault.
- **Other:** Edit search; Explore an example (on limits).
- **Exit:** Results; Step 4; the example.
- **Comp.:** status panels in the search column; locked progress.
- **Data:** `POST /api/runs` and its status codes (Verified).
- **States:** all of the above. The demo's simulated run exists only in local `live:false` copies.
  - **Fix (revision 2):** after an error, the "Search started" status line stays under the error message (Verified, Phase 0). The live status line must be replaced by the error, not left beside it.
- **Desk/Mob:** the same column. The finished panel holds focus.
- **A11y:** `role="status"` for progress and `role="alert"` for errors (Verified); focus moves to the heading; the timer is `aria-hidden` with a polite summary (Verified).
- **Outcome:** the person reaches Results or knows exactly why not.

### F10. Results workspace, Frames R and R-m
- **Obj:** decide which results deserve attention.
- **Entry:** Finished; the header Results link; the workspace tabs.
- **Primary, in order:**
  1. the context line;
  2. count: "7 rated of 15 read in full";
  3. the list: title, sponsor and number, fit, eligibility, award when any, sponsor deadline with days left, status;
  4. the selected result's detail beside the list (desktop).
- **Second.:**
  - **Data retrieval status** (F10a), replacing the "About these results" disclosure;
  - the screening caveat (Verified);
  - the eligibility warning banner when every result needs verification (Verified).
- **Action:** open a result.
- **Other:** filters (fit, eligibility, status, sponsor, sort, search box) with chips and Clear all; **Download CSV**; the j, k and Enter keys (Verified).
- **Exit:** detail; Deadlines; Funding brief; Edit search.
- **Comp.:** workspace shell, tally, filter bar, list and detail split, disclosure.
- **Data:** `signal.run` (`counters`, `results`, `settings`); "Show results rated" from Step 3.
- **States:**
  - the default with the first result selected (desktop);
  - filters too narrow ("No results match these filters", Clear all);
  - nothing rated (Edit search);
  - no search in this tab (Frame E1);
  - sources that could not be read: the count today, listed by name after PR #27 (L3).
- **Desk/Mob:**
  - Desktop: list and detail side by side.
  - Mobile: a list of rows (title, fit, eligibility, deadline), tap to open the detail full screen.
  - The wide table is never squeezed.
- **A11y:** the list is a table with headers (desktop) or a list of buttons (mobile); the keys are documented on the page; the filter count is announced.
- **Outcome:** a short list chosen to act on.

### F10a. Data retrieval status, Frame RS (revision 2, Proposed)
- **Obj:** answer "what did this search actually read, when, and what did it miss?" before anyone relies on a result.
- **Entry:** the Results summary line "Read 6 Dec 2026, 8:43 PM · 3 sources · coverage may be incomplete ▸". It is open by default when there is a coverage gap, and collapsed otherwise.
- **Primary:** one row per source:
  - **Grants.gov:** list read <`grants_gov_listed_at`>, or "in the 15 minutes before the search"; 774 listed, 254 in your window, 252 read in full.
  - **The office's funder list:** 10 funders.
  - **Texas state web search:** 8 pages found, or "did not complete".
- **Second.:**
  - the funnel: 784 listed (774 Grants.gov, 10 funder pages) → 254 in window → 181 shared no term with your entries → 15 checked → 56 not checked because of the limit (L4) → 9 rated;
  - **Could not be read (10):** each address and its error (L3), grouped by source;
  - "Search finished <`retrieved_at`>" and the Run ID.
- **Action:** none. It is a reading panel.
- **Other:** "Rerun search" (L2) when there is a coverage gap; "How sources are read" → How it works #sources.
- **Data:** `source`, `counters`, `retrieved_at`, `run_id`, `source_failures[]` (E4).
- **States:** complete; coverage gap; Texas did not complete; the server sent no failure names (count only, as today).
- **Desk/Mob:** a disclosure under the summary line; on mobile it opens full width above the list.
- **A11y:** a native `details` element; a definition list per source; the gap sentence is text, not colour alone.
- **Outcome:** the person knows how complete the search was, and can quote the Run ID.

### F11. Result detail and evidence, Frames D and D-m
- **Obj:** answer what it is, why it fits, whether you're eligible, when it's due, what's missing, where to verify and what to do next.
- **Entry:** a row in Results; a link from Deadlines or Funding brief.
- **Primary:**
  1. title, sponsor, number, funder type;
  2. **fit** and **eligibility** as two separate badges, with "Fit is not eligibility" stated once;
  3. **Evidence**, in four kinds:
     - **From the announcement:** quoted word for word, coral mark, with the source and date read (Verified);
     - **SIGNAL's reading:** "Why it fits", labelled as SIGNAL's reading (Verified kind label; heading renamed from "Why it matches");
     - **Not stated:** an empty labelled slot, such as "Award: Not stated" (Verified);
     - **Check before applying:** the eligibility points to verify (Verified "what to check").
- **Second.:** "From your entries" (the line of yours it was compared with); how the rating was calculated; the facts (sponsor deadline, internal deadline, award, status); the condition tags.
- **Action:** **Open the official announcement** (new tab).
- **Other:** See deadlines; Draft an alert (High and Medium only, Verified); Previous / Next; Back to results.
- **Exit:** the announcement; Deadlines; Funding brief.
- **Comp.:** detail panel or dialog, the evidence blocks, fact list.
- **Data:** one result in `signal.run.results`.
- **States:** eligible; not eligible; needs verification; no quote for a factor (the factor shows "Not stated"); a Set aside result (shows its rule).
- **Desk/Mob:**
  - Desktop: a panel beside the list.
  - Mobile: full screen, "Back to results" at the top, Previous / Next at the bottom.
  - Proposed: the open result in the URL hash (E3.4).
- **A11y:** a dialog on mobile with focus trapped and returned; the evidence kinds are labelled in text, not by colour alone; the external link says it opens a new tab.
- **Outcome:** a verified decision to pursue, set aside or ask.

### F12. Deadlines, Frame DL
- **Obj:** see the same search's results by date, against your internal deadline.
- **Entry:** workspace tab; See deadlines from a detail.
- **Primary:** "Closer than your internal deadline" (High and Medium inside the lead time, Verified). Then the agenda grouped by month: sponsor deadline, internal deadline, title, fit, eligibility, status, next action. "No fixed deadline" comes last.
- **Second.:** what an internal deadline is (Verified lead text); the sources-read and coverage sentence (Verified); **the Run ID beside the downloads** (revision 2: missing today).
- **Action:** open a result (it opens in Results with the detail).
- **Other:** **Download spreadsheet (.xlsx)** and **Add to calendar (.ics)**, on live searches only (Verified).
- **Exit:** Results; Funding brief.
- **Comp.:** workspace shell, an alert box, a grouped table.
- **Data:** `signal.run`, `lead_time_days`; `/api/runs/{id}/calendar.*`.
- **States:** deadlines; no deadlines ("No deadlines to show", Verified); example and demo (no downloads, with a note saying why).
- **Desk/Mob:** a table on desktop; on mobile, month groups of rows showing date, title and fit.
- **A11y:** dates in full text with tabular figures; the month headings are real headings.
- **Outcome:** the person knows what is due first.

### F13. Funding brief, Frame AD
- **Obj:** prepare an alert about this search's strongest results, for a person to send.
- **Entry:** workspace tab; Draft an alert from a detail.
- **Primary:** "Funding brief for: <context line>". The editable draft is built from High and Medium results (Verified). It is labelled **Simulated sending: nothing leaves SIGNAL** (Verified tag).
- **Second.:** the side list (in this alert, left out at Low, the set-aside count, the coverage prompt, Verified); **Ways to share this list**, which links the CSV, .xlsx and .ics (F14); **the Run ID** (revision 2: missing today). The drafted text should state the search date and that eligibility needs checking.
- **Action:** **Confirm simulated alert** (renamed from "Review and confirm simulated alert"). It is enabled only when the recipient is valid and "I have reviewed this draft" is ticked (Verified).
- **Other:** Copy draft text (P-copy, if approved); Back to results.
- **Exit:** a confirmation message in place (Verified); Results.
- **Comp.:** workspace shell, editor, recipient field, checkbox, side list.
- **Data:** `signal.run`. On live searches, `POST /api/runs/{id}/email` is simulated (Verified). The example only shows a message.
- **States:** draft; nothing to include ("Nothing to include in an alert", Verified); validation errors; confirmed.
- **Desk/Mob:** the editor and side list side by side on desktop; stacked on mobile, with the side list collapsed under the editor.
- **A11y:** the disabled reason is stated in text next to the button; the confirmation is announced.
- **Outcome:** a reviewed draft the administrator sends themselves.

### F14. Empty, loading and error states, Frames E1–E4
- **E1, no search in this tab:** "No search in this tab. Results last only while the tab is open; files you downloaded still work." **Find funding** (primary); Explore an example.
- **E2, nothing rated:** "No funding opportunities fit these criteria." The funnel counts and **Edit search**.
- **E3, filters too narrow:** "No results match these filters." **Clear all**.
- **E4, could not run** (search page): heading, cause, Run ID if any; **Try again** or **Edit search**; Explore an example on limits.
- **Loading:** the search page "Searching" panel (F9). Workspace pages render from the tab and have no loading state (Verified).

### F15. Recorded example workspace, Frames X1 and X2
- **Obj:** show a complete real search without running one.
- **Entry:** Explore an example (Home, footer, errors after 60 seconds or on limits).
- **Primary:** the strip: "Recorded example, not your search. A real search on 25 Nov 2026 for a fictional researcher, Grants.gov only." Then the same Results, Deadlines and Funding brief views. Revision 2: its Data retrieval status says "Recorded 25 Nov 2026. Not read again: deadlines and text may have changed since." It is never presented as current.
- **Second.:** Recording details (Run ID, Verified).
- **Action:** **Start your own search**.
- **Other:** **View original search inputs** (X2, read-only panel); the view tabs.
- **Exit:** Step 1 with your own draft; marketing pages.
- **Comp.:** the workspace shell with the example context and strip.
- **Data:** `recorded-run.js` only.
- **States:** the example's results, deadlines, alert (its send only shows a message, Verified).
- **Desk/Mob:** as the workspace.
- **A11y:** the strip is a labelled region at the top of `main`, so it's read before the content.
- **Outcome:** the evaluator understands the evidence model and starts a search.

---

## G. The 28 critique findings, mapped

**Structural** means the architecture resolves it. **Targeted** means a specific fix inside the new structure. **Visual** means styling only, deferred to Phase 2 step 9.

| ID | Finding (short) | Class | Resolved by |
|---|---|---|---|
| F1 | Recorded mode sticks to the whole tab | Structural | E3.1 (address, never a mode) |
| F2 | Static copy shows the recorded input in place of the visitor's | Structural | E3.2, D7 |
| F3 | Technical page names Grants.gov only | Targeted | F4 (all three sources in §1 and §3) |
| F4 | Four header patterns | Structural | D1–D3 (three intentional shells) |
| F5 | Recorded strip on About, How it works, Technical and admin | Structural | D5 (strip only in the example workspace) |
| F6 | Search reached by three names; the home button lands mid-flow | Structural | D1 (Step 1 cards), the names in the glossary |
| F7 | Results called Results, Opportunities and Results page | Structural | Glossary; D3 view tabs |
| F8 | Two current-page marks on Deadlines and Funding brief | Structural | D3 (the view tabs carry the only active state) |
| F9 | Technical documentation hard to find | Structural | D4 footer, the end of How it works |
| F10 | Method repeated on three pages | Structural | B2 (How it works is the method's single home) |
| F11 | "Leave search" vague | Structural | D2 "Exit search", "entries stay in this tab" |
| F12 | Recorded mode exits only via the strip | Structural | E3.1 |
| F13 | Tab-only results and Run ID not shown where they matter | Targeted | D3 exports line, E3.5 |
| F14 | No single path to share a short list | Targeted | F13 "Ways to share this list" |
| F15 | "For reviewers" names no audience | Structural | Glossary: "Technical documentation" |
| F16 | Find funding leads to the read-only recorded input | Structural | E3.1, E3.2 |
| F17 | "About" vs "About SIGNAL" | Structural | Glossary |
| F18 | Deadlines / calendar / agenda | Structural | Glossary |
| F19 | Eight phrasings of the example link | Structural | Glossary ("Explore an example", "Recorded example") |
| F20 | Search-type labels differ between Home and search | Structural | D1 (Home uses Step 1's labels) |
| F21 | "Privacy and data" vs "Data and privacy" | Structural | Glossary |
| F22 | Two fictional researchers (Alvarez vs Sample) | Targeted | F6 (fields start empty) |
| F23 | "Review" is both Step 4 and the alert file | Structural | Glossary; F9 "See results"; F13 "Confirm simulated alert" |
| F24 | Admin carries the public nav and strip | Targeted (internal) | Out of Phase 2 scope (admin left out); noted for later |
| F25 | Scope sentence twice on the search page | Targeted | F7 (Step 3 only; the sidebar keeps the tab note) |
| F26 | Header, strip and sub-nav stack on phones | Structural, plus Visual | D3 mobile, one-line context |
| F27 | Faded tags at 1.6:1 on the home demo | Visual | Phase 2 step 9 |
| F28 | 91–103 character lines on About and How it works | Visual | Phase 2 step 9 (72ch cap) |

Totals: **19 structural · 7 targeted · 2 visual** (F26 counted as structural).

**Status (revision 2):** F1–F23 and F25–F28 were implemented in Phase 2 steps 1–10 (`0166c8d` to `afafd68`), and the four journeys passed in Phase 3. F24 (admin) stays out of scope. Not individually re-audited for this revision.

### G2. Live-data findings (revision 2, from Phase 0)

| ID | Finding | Resolved by |
|---|---|---|
| LF1 | The pages could not run a live search: the preview was the demo build, and Render had no CORS allow-list | Done in Phase 0 (`8d67f13`, `FORGE_CORS_ORIGINS`) |
| LF2 | The Finished panel claimed all sources "were searched" even when Texas failed | Done (`02a07bc`, `coverageGaps`) |
| LF3 | `retrieved_at` read as the Grants.gov list time, but the list can be up to 15 minutes older | Done in the pages (`02a07bc`); the server field is in PR #27 |
| LF4 | Unread pages are counted but not named (10 in each live search) | Pages done (R3): named and grouped by source when the server sends them. Real names need PR #27 (R1). |
| LF5 | Deadlines and Funding brief don't print the Run ID | Done (R4) |
| LF6 | "Search started" stays in the screen-reader status under the connection error. It was never visible on screen; Phase 0 described it wrongly. | Done (R4): an error clears the status, so only the error is announced |
| LF7 | 56 in-window candidates were not checked because of the 15-judgment cap, and this is visible only in the funnel | Done (R3): the panel says how many were not checked because of the per-search limit |
| LF8 | 47 Grants.gov listings with no closing date are excluded without a mention | F10a: one line, "N listings with no closing date were not included" (needs a counter from the server, or is left unstated) |
| LF9 | forge-signal.vercel.app is one commit behind: a Vercel Hobby commit-author block | L1; owner action (R2, open) |
| LF10 | GitHub Pages still serves the simulated build | PR #27 (redirect; R1, open) |
| LF11 | Render's log records only access lines, not which sources were read | Not addressed (operations); noted in Technical limitations |

### Glossary: one name per thing

| Use | Never (retired) | Where |
|---|---|---|
| **Find funding** | Open SIGNAL; Leave search | header button, the search page, the run button |
| **Results** (the destination, its tab, heading and link) | Opportunities (as a destination); Matches; Results page; Review the results | everywhere |
| **funding opportunity** (one row, in running text) | match | text, counts ("7 funding opportunities rated") |
| **Why it fits** | Why it matches | detail heading |
| **Search type · Research details · Search criteria · Review search** | Review (alone) | progress labels |
| **See results** | Review the results | the Finished state |
| **Deadlines** | calendar, agenda (as names) | tab, heading, text |
| **Funding brief** · **Confirm simulated alert** | Review and confirm simulated alert | tab, heading, button |
| **Set aside** | Excluded, Left out (for the rule-based group) | results and alert |
| **Explore an example** (action) · **Recorded example** (label) | Open the recorded example; See the recorded example; the other phrasings | links and strip |
| **Edit search** · **Start new search** · **Exit search** · **Start over** | Edit this search; Leave search | shells |
| **Technical documentation** | For reviewers | footer, h1 |
| **Privacy and data** | Data and privacy | footer, About |
| **About** | About SIGNAL | navigation |
| **A researcher · A research project · Research topics** | A project; Topics (as type names) | Home cards, Step 1 |

---

## Reference responsibilities

| Reference | Responsibility in FORGE SIGNAL | Access (6 Dec 2026) |
|---|---|---|
| Ramp | Institutional confidence and editorial restraint: the marketing header and Home | Reached earlier (brief audit) |
| Stripe | Technical storytelling and a modular product demonstration: Home and How it works | Reached earlier |
| stripe.design | A strict token system: Phase 2 step 9 | Reached earlier |
| Spade | Intelligence with structured data: the result detail and evidence | Reached earlier |
| Attio, Linear | Workspace density, list and detail, keyboard, one active state: the workspace shell | Reached earlier |
| Easlo (Supahero) | Simplicity and approachability: copy length, one action per screen | Reached earlier |
| GoFundMe | A guided multistep flow that reduces uncertainty: the search shell and steps | Reached earlier |
| Designlab, form best practices | Labels, required and optional marks, inline validation: Steps 2 to 4 | Reached earlier |
| Inspora (Spade) | As Spade | Reached earlier |
| Inspora (Heron AI) | Not assigned | Rendered as an overlay only; not observed |
| X, @sonia_axion | Primary actions one tap away, everything else receding until chosen: the detail's single primary action and its secondary row | Post text read; video not watched |
| X, @wheresryan22 | A list item expanding into its detail with the content scaling together: the mobile transition from Results to detail (Phase 2, reduced-motion safe) | Post text read; video not watched |
| Cosmos 1218535579 | Not assigned (a still of a horizontal row of rounded image cards; too little to assign) | One video frame seen |
| Cosmos 1456149264, 471129396 | Not assigned | Blank without a login |

---

## I. Implementation plan (revision 2, after approval)

Revision 1's ten steps are done (`0166c8d` to `afafd68`, checked in [PHASE3.md](PHASE3.md)). Revision 2 is small and ordered by dependency. Every step runs `pytest -q` from `backend` and checks in the browser pane against **stored runs and the local fake server**. No paid search is run unless a step says so and you approve it.

| # | Step | Depends on | Main files | Acceptance criteria | Verify | Size |
|---|---|---|---|---|---|---|
| R1 | Merge PR #27, deploy Render, check the redirect | your merge | none (deploy) | The live commit equals `main`. A live response carries `source_failures` and `source.grants_gov_listed_at`. `/` and `/latest/results.html?x#y` redirect to forge-signal.vercel.app with the same path. | Render dashboard; curl; **one paid search, only with your OK** | S |
| R2 | Make the public address current (L1) | your fix for the commit author | preview repo | forge-signal.vercel.app serves the same `app.js` as the preview (`coverageGaps` present) | curl both addresses | S |
| R3 | Data retrieval status panel (F10a), unread pages named (L3), the cap count (L4) | R1 for real names; stored runs before then | `results.html`, `app.js` `provenance`, `app.css` | Every field in E4 shown as specified. Open when there is a gap. Without `source_failures`, it shows the count only and says nothing more. | Stored live run `d76818e3…` + an injected failure list on the fake server; 390 and 1440 | M |
| R4 | Run ID on Deadlines and Funding brief; the status-line fix (F9) | none | `calendar.html`, `review.html`, `app.js` | Same Run ID on all three views. After an error, only the error is announced. | Fake server: blocked request, then a stored run | S |
| R5 | Rerun search (L2) | L2 approved | `app.js` workspace shell, `match.html` | It opens Step 4 with entries kept and the cost note. Nothing is sent until Find funding. | Browser walk; check no POST is sent before Find funding | S |
| R6 | Copy draft text (L5) | L5 approved | `review.html`, `app.js` | It copies the edited draft and announces "Copied" | Browser; clipboard check | S |
| R7 | Documentation: How it works renames and "Live funding sources"; Technical "Live data pipeline" and "Technical limitations" | none | `how-it-works.html`, `technical.html`, `test_pages_consistency.py` | Headings as in B2. Three sources named with when each is read. Limitations name the judgment cap, undated listings, unread pages and tab-only results. | Existing consistency tests + a heading test | M |
| R8 | Phase 3 loop on the revision | R3–R7 | all | Screenshots at 1440, 1024, 768, 390 and 320; at most three refinement passes; the J criteria rechecked | Fixtures and stored runs only | M |


**Progress (6 Dec 2026).** R3 to R8 are done on `ux/phase2-architecture` and checked against the local fake server, with a real stored run and three injected unread pages; no paid search was run. R8 found one problem and fixed it: at 390 px the Rerun cost note sat below "Before you search", under the fold, so it now comes first on Step 4. R1 and R2 wait on you: merging PR #27, and the commit-author fix on Vercel. Not checked: VoiceOver on the new panel, and the panel with a real `source_failures` list from Render (needs R1).

`docs/TECHNICAL_DOCUMENTATION.md` holds R7's text, but `docs/ux/tools/build_technical_page.py` was already behind the hand edits from Phase 2 (title, eyebrow, §1 sources). Running it reverts them, so `technical.html` was edited by hand. The generator needs updating before it is run again.

---

## J. Acceptance criteria (the brief's definition of done)

| Criterion | How it is checked | Status (6 Dec 2026) |
|---|---|---|
| The deployed frontend talks to the live Render backend | A preflight and `POST /api/runs` from the Vercel origin; the Render log | **Met** on forge-signal-preview.vercel.app. forge-signal.vercel.app is live but one commit behind (R2). |
| Every new search retrieves current funding information | `source` counts, `retrieved_at`, the Grants.gov list time | **Met** (run `d76818e3…`). The list time is shown only after PR #27 (R1). |
| Results are specific to the submitted profile | Quotes from "your entries" match the profile; BM25 ranks against the profile | **Met:** all profile quotes were found in the submitted profile |
| Opportunities are authentic and traceable | `verify_run.py`: number, title and deadline match the source | **Met:** 9 of 9 |
| Supporting evidence can be verified | Every quote is found in the announcement text | **Met:** 9 of 9, none rejected |
| Recorded examples never override live searches | Storage before and after opening `?example=recorded` | **Met** |
| Failures never produce fabricated results | Blocked request → "could not be reached", nothing stored | **Met.** R4 clears the stale screen-reader status. |
| Retrieval timestamps are accurate | Server times only; the list time when reported | **Partly met:** the finish time is from the server; the list time needs R1 |
| API credentials remain secure | Grep of the served files; config holds only the address | **Met** |
| Search limits remain enforced | No limit, cap or code rule changed; limits are checked on the server | **Met** (unchanged; not load-tested) |
| The researcher journey works on desktop and mobile | Phase 3 journeys at 390, 1024 and 1440 | **Met.** Revision 2 screens checked at 1440, 1024, 768, 390 and 320 (R8): no horizontal overflow. VoiceOver not checked. |
| Marketing and product feel like one experience | Shells, glossary and footer (D1–D5) | **Met.** R7 aligned the How it works and Technical headings with the brief. |
