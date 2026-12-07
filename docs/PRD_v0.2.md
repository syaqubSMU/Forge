# FORGE SIGNAL: Product Requirements Document v0.2

Status: DRAFT for customer review (Shazia Yaqub). Date: 23 Nov 2026.
Governing scope: **Forge Signal – Business Case (Nov 23, 2026)**. This PRD **supersedes PRD v0.1** (Nov 21, discovery-only). Anything not in the Business Case is in section 11 (Future builds).
Context: ITOM 6216 capstone. **Status update, 7 Dec 2026:** the redesigned SIGNAL pages (Home, Find funding, Results, Deadlines, Alert review, About, For reviewers, Admin) are on `main` (D-23, 6 Dec) and served on Vercel (`https://forge-signal.vercel.app`); the GitHub Pages addresses only redirect there. Searches read their sources at the moment they run: Grants.gov, a list of funder pages chosen by the research office and, in the current version, a Texas state web search; the earlier stored copy is no longer read. Every result on the pages comes from a live search, except one saved real run shown read-only as the recorded walkthrough. The engine has cost per run, access codes and an open window; the PI lookup exists as an API (`POST /api/pi/search`) but no page uses it; email is simulated in every mode. The paragraph below is the status as of 25 Nov 2026, kept for the record. Status as of 25 Nov 2026 (source: `backend/README.md` and `docs/ARCHITECTURE.md`). **Built:** the FastAPI engine (live Grants.gov pull and stored copy, model adapter with a mock default, quote validator, rubric-calculated fit tiers, calendar and `.ics`/`.xlsx` exports, dummy email, admin API, run log on SQLite or Postgres) and the SIGNAL pages, connected to the engine in live mode (Match, Results, Calendar, Review). **Not built or not finished:** PI lookup by name (OpenAlex), unit/faculty matching (FR-4), real email, the Settings page in live mode (still sample data), cost per run, and any measured accuracy (the gold-set labels are blank). Speed and retrieval improvements are under architect review and are not yet in the integrated code. The public GitHub Pages copy of `public/signal/` shows fictional sample data only.

---

## 1. What we are building
A public, no-login web app that acts as a working agent for SMU research development. Given a PI, a project description, a keyword search, or an opportunity plus a unit, it:

1. **Matches** funding opportunities and researchers, using live pulls from the web.
2. **Rates fit** (High / Medium / Low) and **eligibility** (Eligible / Not eligible / Needs verification), each with a citation, and flags archived or replaced postings.
3. Builds a **calendar** (sponsor deadline plus computed internal deadline) with `.xlsx` and `.ics` export.
4. Drafts an **alert email** that a person must review and confirm before it can be "sent".

An **admin dashboard** (back end) sets defaults and shows the run log. The run log holds everything about runs and researchers; the only other stored data are admin settings, rubric versions and the public Grants.gov copy (revised 25 Nov 2026, see D4).

## 2. Decisions that govern this PRD
| # | Decision | Source |
|---|---|---|
| D1 | The Business Case is the single source of truth; PRD v0.1 is superseded. | Customer, Nov 23 |
| D2 | One UI only: the "Signal" page set from the final wireframe (Home, Match, Results, Calendar, Review, About, Visual language, Settings). *Update 6 Dec 2026: the built set is Home, Find funding, Results, Deadlines, Alert review, About, For reviewers and Admin; there is no Visual language page, and Settings redirects to Admin.* The Workbench, Prompt Builder and old Explorer are removed from the product. | Customer |
| D3 | The Explorer/Match page is a real working agent, not a preview. | Customer |
| D4 | No Grants.gov sync in v0.2 as first written. **REVISED 25 Nov 2026 (customer-approved for the demo):** the engine keeps a stored copy of Grants.gov's public opportunity records and their text, refreshed by an admin ingest, and stamps every result with the retrieval time. Faculty evidence is still supplied per run or fetched live. No faculty index. | Customer |
| D5 | **One database: the run log** (inputs, outputs, citation-check results, outcomes, chatbot entries). | Customer |
| D6 | Citations are required now. Every claim carries a quote and source; a validator rejects unsupported quotes. | Customer |
| D7 | Email is a **dummy** for now (log-only or a test mailbox). Real SMU sending is deferred. | Customer |
| D8 | Model: our own agent behind the adapter. The demo key is personally funded (demo only); the admin console must be able to switch to an OIT-approved platform when OIT requires. Provider not final (O1). | Customer |
| D9 | **Default scope** (Dedman College / SMU / organization / Texas, etc.) is set in the admin dashboard. | Customer |
| D10 | Schedule: working demo **Dec 2**; show to people **Dec 2 to 4**; refine **Dec 4 to 6**; demo and final submission **Dec 6**. | Customer |

## 3. Users
- **Visitor (public, no login):** grants staff, faculty, testers. Runs matches, views results and the calendar, reviews and "sends" an alert.
- **Administrator (Shazia):** logs in to the dashboard. Sets defaults, scope, model connection, caps and retention; reads and exports the run log.

No other roles in v0.2.

## 4. Hard rules (non-negotiable)
1. **No stored faculty index and no stored researcher profile.** Researcher evidence is supplied or fetched live and kept only inside that run's log record. **REVISED 25 Nov 2026:** public opportunity records from Grants.gov may be stored (customer-approved for the demo); they contain no researcher information and no judgments.
2. **Every claim has a citation** (source URL, exact quote, retrieval date). The validator rejects any quote not found in its source text. Missing evidence displays exactly: "No explicit support found in the provided sources."
3. **Eligibility is never guessed.** If sources are silent it is "Needs verification".
4. **A person reviews before any email.** No automatic sending. The reviewer ticks a confirmation; the recipient is entered per send and logged.
5. **Keys and passwords live only on the server.** Never shown on the page, returned by the API, or written to logs. No "bring your own key" option.
6. **Dates, deadlines, the calendar, and exports are plain code, not the model.** The model sits behind an adapter so it can be swapped.
7. **Fit is a word, never a percentage.** Wording never says "non-competitive" about a named person.
8. **Public and Private data only.** Inputs must not contain Restricted data (student, health, financial records). The page says so, and the run-log notice repeats it.
9. **Per-visitor rate limits, a daily cap, and a saved-run fallback** keep the public link stable. Settings and the log are admin-only.

## 5. Functional requirements

### 5.1 Match (the working agent)
| ID | Requirement |
|---|---|
| FR-1 | One prompt box accepts: a PI name; a project description (key terms extracted); a keyword query; or "opportunity + unit". |
| FR-2 | **PI name:** fetch public publication records live (OpenAlex first; ORCID/Crossref later) and extract expertise terms. Show the sources used. |
| FR-3 | **Project description / keywords:** extract key terms, then search live for opportunities. |
| FR-4 | **Opportunity + unit (e.g., Biology):** read the unit's public faculty listing live (cap: 25 faculty per run, admin-editable) and rank who fits. |
| FR-5 | **Live opportunity pull:** read the Grants.gov public API at run time (not a sync). **Measured 2026-11-23:** `search2` keyword matching is unusable for narrow research terms ("photoreceptor" returns 0 hits, "chemistry" returns 47) and its hits carry no synopsis text, so SIGNAL does **not** search by keyword. It pages the whole corpus (790 posted + 588 forecasted in ~1.4 s, `rows=500`), filters by the deadline window in plain code, then calls `fetchOpportunity` (~0.2-0.4 s each, run concurrently) for a bounded shortlist to get the real text. A curated list of state and foundation pages may be read live (see O3) *(future: only Grants.gov is implemented)*. The opportunity list is held in process memory for `cache_ttl_minutes` (default 15) and is **never written to the database**, so the no-stored-index rule holds; each run logs its own retrieval time. **REVISED 25 Nov 2026:** when the stored copy exists, runs read it and report when it was retrieved; until the first ingest they pull live as described. **REVISED 7 Dec 2026 (registry knowledge base, DR-11):** a search ranks the registry knowledge base (the stored Grants.gov copy, posted and forecasted, all closing dates, plus the funder pages on the research office's list) and re-reads the top 15 official pages live before judging; the deadline window groups results and no longer excludes them; there is no open web search. [[CONFIRM against the merged code]] |
| FR-6 | Honor the active **scope** and **settings**: unit/institution, funder types (federal / state / foundation / any), deadline window, internal lead time, and minimum fit. Defaults come from the admin dashboard; the visitor may change them for the run. |
| FR-7 | If no researcher profile is available, matched opportunities still go onto the calendar with Fit shown as "Not assessed". |

### 5.2 Fit and eligibility
| ID | Requirement |
|---|---|
| FR-8 | Rate alignment **High / Medium / Low** (from the fit tiers in section 5.7) and eligibility **Eligible / Not eligible / Needs verification**, each with citation(s). |
| FR-9a | Caps and counters: `max_detail_fetches` (250), `max_judgments` (15), `source_concurrency` (8), `source_timeout_s` (30). Every run records opportunities listed, in-horizon, details fetched, judged, not judged because of the cap, source failures, and input/output tokens. With the registry knowledge base (DR-11) the stored copy is the retrieval index, `FORGE_RETRIEVAL` selects it, and the run also records how many of the 15 re-reads fell back to the stored text. [[CONFIRM]] A source that cannot be read fails the run visibly; individual detail or model failures are recorded per opportunity and never silently dropped. |
| FR-9b | **Prefilter:** the shortlist is ranked by shared terms between the researcher profile and the opportunity's full text, purely to bound model spend. It is a cost control, never a fit judgment, and the terms it matched are shown with each result. |
| FR-9 | Flag **archived or replaced** postings (e.g., an NSF solicitation superseded by a newer one) by plain-code status checks plus the source's own status text, and show the replacement link if found. |
| FR-10 | The citation validator checks every quote against the fetched source text. Failures display "No explicit support found in the provided sources." and are counted in the run log. |
| FR-11 | Model output must conform to a fixed JSON schema. Invalid output is retried once, then shown as a failed step (never silently dropped). |

### 5.3 Calendar and export
| ID | Requirement |
|---|---|
| FR-12 | Every match appears on a calendar with **sponsor deadline** and **internal deadline** (sponsor deadline minus lead time). Defaults: next **3 months**; lead time **14 days**; both admin-editable and changeable per run. A search profile may set a longer horizon (e.g., rolling 12 months, per section 5.7). |
| FR-13 | Export the calendar to **.xlsx** and **.ics**. Deadlines missing from the source stay "Not specified" (never zero or invented). All-day events; the sponsor sets time zone. |
| FR-14 | All date arithmetic is deterministic code with unit tests, including the 14-day default and the holiday period. |

### 5.4 Review and alert
| ID | Requirement |
|---|---|
| FR-15 | Draft an informational alert (marked DRAFT) from the selected matches. The reviewer can edit it. |
| FR-16 | Sending requires a ticked confirmation and a recipient entered by the visitor. **For now the sender is a dummy:** the email is written to the run log. Email is simulated in every mode; nothing is delivered. Real delivery is behind the same interface. |
| FR-17 | The review screen shows who is and is not surfaced (all High, Medium and unverified results), so a person can check coverage before sending. |

### 5.5 Admin dashboard (back end, login required)
| ID | Requirement |
|---|---|
| FR-18 | **Scope defaults:** choose the default scope level (Dedman College / SMU / an organization / state, e.g. Texas), the units in scope, and funder types. Stored as admin settings and applied to every new run. |
| FR-19 | **Model connection and switch:** the admin selects the active model provider and enters each provider's API key (stored server-side, never displayed after saving). The demo uses a personally funded key; the admin can **switch the active provider to an OIT-approved platform at any time**, effective on the next run with no redeploy. Each run logs the provider and model used, and every switch is written to an admin audit entry (who, when, from, to). Matching, validation and calendar logic do not change. |
| FR-20 | **Limits:** per-visitor rate limit, daily cap, faculty-per-run cap (25), calendar window (3 months), lead time (14 days), minimum fit. |
| FR-21 | **Email:** dummy mode on/off, test mailbox address, sender label. *(The settings exist; email is simulated in every mode and nothing is delivered, including to the test mailbox.)* |
| FR-22 | **Run log viewer:** search, filter by date/user input/outcome, open one run to see inputs, sources, citations, validator results, calendar and email draft; export CSV. |
| FR-23 | **Retention:** 90 days, then archived by the administrator's manual retention action (`POST /api/admin/retention/run`). Visitor notice: "Runs, inputs and calendars are logged for the pilot report, kept for 90 days, then archived. Only the administrator can see them." |
| FR-24 | The admin can edit and save run-log **annotations** (e.g., a reviewer marks a High match as agreed/disagreed) to build the gold-set accuracy figures. |

### 5.6 Public pages
Home, Match (with Results, Calendar and Review views), About, and a Settings page that is admin-only. All from the final wireframe/design canvas. About states plainly what the agent does, what it does not do, and the AI/human boundaries (reuse `docs/SIGNAL_BOUNDARIES.md`, updated).

### 5.7 Search profile and fit rubric (customer methodology)
The customer's funding-search method is a **template**, not hard-coded for one person. Each run uses a **search profile** (supplied by the visitor, or a saved admin default). A de-identified worked example is in `docs/examples/search_profile_example.md`.

| ID | Requirement |
|---|---|
| FR-25 | **Search profile fields:** investigator (name, institution); career stage (and an exclusion rule, e.g., skip early-career-only programs); research lanes (terms the science is genuinely about); positioning rules (e.g., "cancer only with a real mechanism bridge"; "defense only where sensing/biophysics is central"); search horizon (rolling N months from today); minimum award (none by default); generic calls allowed (yes/no); sponsor types to search (federal, defense, state, foundation, international, industry); trainee search on/off. |
| FR-26 | **Never infer a new research identity from a solicitation keyword.** Fit is judged against the profile's lanes only. The reason must name the concrete bridge to the investigator's established science, or state the collaboration/repositioning required. |
| FR-27 | **Fit rubric (four tiers plus exclude).** The agent assigns a tier; the page shows the High/Medium/Low word and the tier label. Never a percentage. |
| FR-28 | **Source hierarchy:** (1) official sponsor/solicitation page, (2) Grants.gov/Simpler.Grants.gov/SAM.gov, (3) institutional guidance, (4) ProposalCentral/foundation portals, (5) Halo/corporate portals, (6) aggregators. A deadline, eligibility or status claim must cite level 1 or 2. A claim supported only by levels 3 to 6 shows **"Unverified: discovery source only"** and stays "Needs verification". |
| FR-29 | **Fixed vs rolling vs watch:** each result is labelled Open / Upcoming / Rolling / Invitation only / Watch / Closed. Rolling programs show "rolling/anytime" (no invented deadline) and the prerequisite step (program-officer contact, white paper). An expected annual cycle is **WATCH: date not yet announced**, never shown as a deadline. |
| FR-30 | **Calendar table columns:** Opportunity, Sponsor, Type, NOFO/Call ID (own column), Fit, Relevance, Next fixed date, Application period/milestones, Other dates in window, Status, Amount/scale, Eligibility/conditions, Recommended next action, Official source, Date verified. Fixed, rolling and watch items are shown in separate groups, and the export keeps the same columns. |
| FR-31 | **Closing summary:** top 5 opportunities for the window, anything needing action within 45 days (computed by code, not the model), and a watch list. The trainee table (graduate students and postdocs) is a profile option and is **future** unless the customer moves it into the pilot (O12). |

**Fit tiers**
| Tier | Definition | Page word | Treatment |
|---|---|---|---|
| Direct fit | Close match to established research; little or no repositioning; investigator can lead. | **High** | Pursue. |
| Very strong fit | Strong alignment; may need sponsor-specific framing, a collaborator or interdisciplinary positioning. | **High** | Pursue after a targeted check. |
| Strong fit | Relevant, but depends on a specific topic, partner or application bridge. | **Medium** | Keep active with the stated condition. |
| Conditional fit | Scientifically adjacent; only with a clear solicitation, topic or collaborator bridge. | **Low** | Secondary or watch. |
| Low priority | Keyword overlap only; science would be stretched. | (excluded) | Not shown in results; kept in the run log only. |

### 5.8 Admin-reviewed fit criteria and template workbook
Two kinds of input are kept apart. **Criteria** (the rubric, source hierarchy, status vocabulary, output columns, search rules) are institutional and are stored, versioned and reviewed by the admin. **Investigator profile** (research lanes, career stage, positioning rules) describes a named person, so it is supplied **per run** and kept only in that run's log record (hard rule 1), unless the customer later approves a stored index (future).

| ID | Requirement |
|---|---|
| FR-32 | **Fit criteria editor (admin):** view and edit the rubric tiers and tier-to-word mapping, source hierarchy, status vocabulary and flags, output columns, search-profile field list, positioning-rule templates, and the prompt text sent to the model. |
| FR-33 | **Draft, review, publish:** edits are saved as a draft with a diff against the published version. Only an explicit admin **Publish** makes them live. Every version is kept with who, when and why. |
| FR-34 | **Run snapshot:** each run records the criteria version and the profile it used, so any result can be explained and reproduced. |
| FR-35 | **Template workbook (.xlsx):** the admin can download a blank template and upload a completed one. Fixed sheets (Instructions, Rubric, Factors, Tiers, Rules, Examples, Profile) map one-to-one to the criteria and profile fields (`backend/app/template_xlsx.py`). An uploaded workbook is parsed, shown as a **preview with errors and diffs**, and takes effect only after admin approval. Unknown or missing sections are reported, never guessed. |
| FR-36 | **Per-run investigator profile upload:** a visitor or the admin can upload the same workbook (or fill a form) for one run. Its research lanes are treated as a **cited source**: fit reasons must quote the profile text, and the validator checks the quote against it. |
| FR-37 | **Fit score normalization:** workbook scores such as "4.5-5/5", "4/5 team" or "5/5 for right candidate" are parsed into a tier (lower bound of a range) plus a free-text **condition** (team, conditional, institutional, invitation). The page shows the word (High/Medium/Low), the tier label and the condition. |
| FR-38 | **Status and flags:** a status (Open / Upcoming / Rolling / Watch / Closed) plus separate flags (Limited submission, Nomination required, Invitation only, Institutional application, Reconfirm topic, Closing soon), instead of free-text combined statuses. |
| FR-39 | **Computed columns:** "Days to next date", "needs action within 45 days" and the next fixed date are computed by code from the verified dates. A "Date verified" value is the date the app checked the official source, never copied from the upload. |
| FR-40 | *(Future, not built.)* **Watched sources:** the profile or criteria may list official source URLs (sponsor pages, foundation program pages) that the agent reads live each run. Sources with no readable public page are shown as discovery links only (O14). |

**Template review notes (from the customer's worked example)**
- Translatable as configuration: search decisions, research lanes, SOP steps, source hierarchy, fit tiers, status vocabulary, output columns, and the trainee table as a second output table.
- Translatable with the model plus citations: research relevance, fit tier, eligibility conditions, next action.
- Computed by code: days to next date, rolling vs fixed grouping, 45-day action list.
- Not feasible to automate fully by Dec 2: open-ended web discovery across foundations, Halo, ProposalCentral and GrantWatch; verification of every lead against its official page. Pilot approach: Grants.gov live plus a curated list of official source pages (FR-40), with other sources as discovery links.

### 5.9 How fit is calculated (explicit criteria)
**Step 0 is the investigator profile; fit is calculated from it.** The model never decides a tier on its own. It extracts **factor values**, each with a citation. **Plain code** turns the factors into a tier (`backend/app/fit.py`, with tests). The page shows "How this fit was calculated" for every result.

| ID | Requirement |
|---|---|
| FR-41 | **Profile builder (step 0):** from a PI name, fetch public publication records (OpenAlex) and the faculty page live, and propose research lanes, each backed by quoted evidence (titles, abstract text, profile text). A human (admin or the PI) edits and confirms the lanes, career stage and positioning rules before any matching. The confirmed profile is used for that run only and is not stored (O15). |
| FR-42 | **Factors the model extracts (each with a quote):** (a) *centrality*: is the PI's established science central, partial, adjacent or absent in the program scope; (b) *repositioning needed*: none, sponsor framing, a partner or bridge, or a stretch; (c) *can the PI lead*; (d) *career-stage restriction* that excludes the PI; (e) *positioning-rule violation* (for example cancer with no real mechanism bridge). |
| FR-43 | **Tier calculation (code):** ordered rules. Career-stage exclusion, no centrality, or a stretch gives **Excluded**. Adjacent gives **Conditional**. Central with no repositioning gives **Direct** (or **Very strong** if the PI cannot lead). Central needing framing gives **Very strong**. Central needing a partner gives **Very strong** if the PI can lead the team and **Strong** if not. Partial overlap gives **Strong**. A positioning violation caps the result at **Conditional**. |
| FR-44 | **Words:** Direct and Very strong show **High**; Strong shows **Medium**; Conditional shows **Low**; Excluded is hidden from results and kept in the run log. |
| FR-45 | **Transparency:** each result lists the factor values, the quote behind each, and the rule that fired. Each factor in the rubric carries a `conservative_default` and an `evidence_required` flag; when a required quote is missing or unsupported the factor falls back to that default and the substitution is shown in `adjustments`, so an unsupported claim can never raise the tier. A factor with no supported quote defaults to the conservative value (centrality "none" or repositioning "stretch" cannot be assumed away; unsupported claims reduce the tier). |
| FR-46 | **Eligibility is separate from fit.** It uses the stated career-stage, citizenship, institutional and team conditions and is "Needs verification" when sources are silent. Only a stated career-stage exclusion removes an item from fit results. |
| FR-48 | **Publish gate:** a rubric can be published only if it passes validation (every factor combination gets a tier; no unreachable rules; known names only), has at least one worked example, and all its worked examples pass. Each run logs the `rubric_version` (content hash) and the IDs of the rules that fired. |
| FR-47 | **Admin-editable:** the tier rules, the factor definitions and the positioning-rule templates are part of the fit criteria in section 5.8 (draft, diff, publish, versioned). |

| Centrality | Repositioning | PI can lead | Tier | Shown as |
|---|---|---|---|---|
| central | none | yes | Direct | High |
| central | none | no | Very strong | High |
| central | framing | any | Very strong | High |
| central | partner | yes | Very strong | High |
| central | partner | no | Strong | Medium |
| partial | none, framing or partner | any | Strong | Medium |
| adjacent | none, framing or partner | any | Conditional | Low |
| none, or any with "stretch", or career-stage excluded | | | Excluded | hidden |
| any above, with a positioning violation | | | at most Conditional | Low |

## 6. Data: the run log and the stored public opportunity copy
One record per run (plus child rows):

| Field | Notes |
|---|---|
| `run_id`, `created_at`, `visitor_hash` | Hashed visitor ID for rate limiting; no personal data. |
| `input_type`, `input_text` | PI name / project text / keywords / opportunity+unit. |
| `scope_snapshot`, `settings_snapshot` | Settings in force for the run. |
| `sources[]` | URL, retrieval timestamp, status code, text hash. Source text is stored only if needed to re-verify citations; capped and purged on retention. |
| `matches[]` | Opportunity (title, number, status, replaced-by), researcher, fit, eligibility, deadlines. |
| `citations[]` | Quote, source, `validated` true/false, failure reason. |
| `calendar` and `export_events[]` | Generated items; downloads counted. |
| `email_events[]` | Draft text, recipient entered, confirmation ticked, mode (dummy/test), timestamp. |
| `chat_entries[]` | If the site chatbot is used, prompts and replies are logged with the same notice. |
| `model`, `latency_ms`, `tokens`, `errors` | For cost and speed measures. |
| `annotations[]` | Admin review notes for the gold set. |

Admin settings (scope, adapter, limits, email mode) are held in a small settings table in the same database, together with rubric versions, the stored public Grants.gov opportunity copy (`opportunities`) and a log of every Grants.gov request (`api_calls`). **No faculty or researcher-profile tables.**

## 7. Architecture (recommendation, not mandate)
- **Front end:** static pages built from the final wireframe, wired to the API. Existing brand tokens (Trust Blue #244B70, Forge Coral #E98262, Sora/Inter).
- **Back end:** Python FastAPI. Modules: `adapters/model` (chatbot/LLM behind one interface), `sources` (Grants.gov, OpenAlex), `validator` (quote-in-source), `calendar` (plain code), `exports` (.xlsx/.ics), `access` (tester access codes; the daily caps and rate limit are enforced in `main.py`). *Future, not built: a faculty-page reader, curated state/foundation sources, a separate `mailer` (email is a logged dummy inside `main.py`), a `limits` module.*
- **Database:** a managed Postgres (or SQLite for local), holding the run log, settings, rubric versions and the public Grants.gov copy (no faculty or researcher-profile tables).
- **Secrets:** environment variables; never committed.
- **Pipeline per run:** parse input → live fetch → retrieve relevant passages → model returns schema-valid JSON with quotes → validator checks quotes → plain-code dates/status/calendar → persist run → render.

## 8. Non-functional requirements
- **Accessibility:** design to WCAG 2.2 AA (covers SMU's 2.1 AA). Keyboard operable; status never by colour alone; visible focus; semantic structure.
- **Performance:** first result within 30 seconds for a typical run (Business Case target); progress shown for long runs.
- **Reliability:** if a source is down, say so and show the saved-run fallback instead of failing silently.
- **Security:** server-side calls only; input validation; admin auth; rate limiting; no raw secrets in logs; HTTPS.
- **Privacy:** no accounts for visitors; the log notice is always visible near the run button; no Restricted data.
- **Fair use:** respect Grants.gov and each website's terms; identify the client; cache politely within a run; honor robots rules for faculty pages (confirm permission, O4).

## 9. Acceptance and measures
| Measure | Target |
|---|---|
| Time to triage one announcement | Half the manual baseline (timed on 3 real announcements); first result in 30 s. |
| Citations supported by source | 100%; failures shown as "No explicit support found". |
| Eligibility guessed when sources are silent | 0 (always "Needs verification"). |
| Archived/replaced postings caught | All known cases, including the NSF replacement. |
| High matches a reviewer agrees with | Rate reported; aim for a clear majority (gold set of 8 to 10 cases). |
| Tester usefulness, trust, clarity | Ratings and top issues reported; top issues fixed. |
| North Star: qualified opportunities routed per month | Counted from the run log against a baseline counted first. |

Test plan: unit tests (dates, calendar, validator, schema, status mapping); integration tests with mocked Grants.gov/OpenAlex/faculty pages; API tests; end-to-end (enter input, view results, export, review, dummy send, check the log); signed-out test of the public link; accessibility scan and keyboard pass.

## 10. Schedule (working back from Dec 6)
| Dates | Milestone |
|---|---|
| Nov 24 to 25 | Confirm wireframe export, model/chatbot platform and API key, hosting account (O1, O2, O5). Backend skeleton, adapter, settings, run-log schema. |
| Nov 26 to 28 | Live pulls (Grants.gov, OpenAlex), validator, fit/eligibility schema, calendar + exports (with tests). |
| Nov 29 to Dec 1 | Front end from wireframe wired to API; admin dashboard; dummy mailer; rate limits. |
| **Dec 2** | **Working demo.** |
| Dec 2 to 4 | Show to testers; collect ratings; gold-set and baseline timing. |
| Dec 4 to 6 | Refine, fix top issues, signed-out test. |
| **Dec 6** | **Demo and final submission.** |

## 11. Future builds (not in v0.2)
Multi-source opportunity database (state, foundation, other sponsors); per-researcher grant funnel (identified, alerted, interested, LOI, submitted); weekly digest; broader state/foundation coverage and other colleges' directories; optional stored faculty index; real SMU email sending; cross-college collaborator-pair team view (customer to confirm, O6); NSF coverage validation as a recurring check; SSO for admins; move to the next approved AI platform.

Removed from the product: the Workbench, Prompt Builder, browser-only profile registry, localStorage shortlist, and the Explorer's fictional records.

## 12. Risks
| Risk | Mitigation |
|---|---|
| An existing chatbot platform may not return strict structured output or exact quotes. | Test early (O1); validator and schema are mandatory; fall back to a direct LLM API behind the same adapter. |
| Live pulls are slow or blocked; faculty pages vary by department. | Caps, timeouts, saved-run fallback; start with 2 to 3 pilot units. |
| Public link with an API key can be abused. | Rate limits, daily cap, admin-set budgets, no key on the page. |
| Run log holds names and queries. | Notice, 90-day retention, admin-only access, no Restricted data. |
| Nine days to a working demo. | Thin vertical slices; PI-name path first; cut FR-4 or FR-24 before cutting citations. |
| Governance of a public hosted app (hosting, ownership, data protection, SSO, WCAG). | Start the OIT review now using the `app-hosting-self-review` skill; check overlap with existing SMU research-administration systems. |

## 13. Open items (customer to answer; not guessed)
- **O1** Which existing chatbot becomes the model adapter, and can it return structured JSON with quotes? Provide its API access.
- **O2** Hosting account for the deploy, and the live URL for the Business Case and slides.
- **O3** Which curated state and foundation sources are in the pilot (if none, federal only).
- **O4** Written confirmation that public faculty pages may be read live. Which units are in the pilot?
- **O5** Final wireframe export (all pages) and the design canvas file.
- **O6** Is the cross-college collaborator view in the pilot or future? (Default here: future.)
- **O7** Does the `.xlsx` attach to the alert email, or is it a download only? (Default here: download only.)
- **O8** NSF validation: kept as a manual pilot-report check, not a product feature. Confirm.
- **O9** Admin sign-in method for the pilot (simple password for now; SSO later).
- **O10** Real API key and daily cap values.
- **O11** Confirm the tier-to-word mapping (Direct and Very strong = High; Strong = Medium; Conditional = Low; below that excluded), or keep the 5-point numbers on the page instead of words. The Business Case says "High, Medium or Low".
- **O12** Is the trainee (graduate student and postdoc) search in the pilot? Default here: future.
- **O13** The 12-month horizon in the example versus the Business Case default of 3 months: keep 3 months as the app default with the profile able to extend it?
- **O14** Sources such as ProposalCentral, Halo, GrantWatch and CPRIT may have no public API or may restrict automated reading. Which are in the pilot? Default here: Grants.gov plus official sponsor pages read live; the rest as discovery links.
- **O15** Confirm: criteria are stored and admin-reviewed, while the investigator profile is uploaded per run and not stored (default here). Or does the customer approve saving profiles for repeat refreshes?
- **O16** Which official source pages should the pilot read live (the "Official source" column of the example is a candidate seed list)?
- **O17** The example mixes combined statuses (e.g., "OPEN - LIMITED SUBMISSION"). Confirm the status-plus-flags split in FR-38.
- **O18** Confirm the tier rules in section 5.9 against how you score by hand (especially "partial overlap = Strong" and "cannot lead = Very strong"). Test them on 5 to 10 rows of your workbook.
- **O19** Calibration: the rules reproduce all 21 PI-sheet tiers (factor values proposed from the sheet text; please review `backend/evals/private/pi_sheet_factors.json`, which is private and not in the repository). Ranges such as "3.5-4/5" are read at their lower end; confirm.
- **O20** `api.openalex.org` is blocked by the session's network policy, so FR-2 (PI publication lookup) is not yet possible. The host needs to be allowed; I will propose that change for approval when building the profile builder.
- **O21** Grants.gov sponsor names are sometimes a person's name rather than an agency (e.g. a grantor contact). Confirm whether to display the agency code instead when the name looks malformed.

## 14. Amendments since v0.2 (25 Nov 2026, owner decisions; detail in `docs/ARCHITECTURE.md` DR-8 and DR-9)
These amend sections 3, 4 (hard rule 9), 5.5 (FR-20) and 9 where they differ, and where the course rubric requires otherwise (A8). Everything not listed here is unchanged.
| # | Amendment | Source |
|---|---|---|
| A1 | **Public view: live searches, plus one recorded walkthrough.** (Replaces the earlier A1, a recorded run on the static site; amended 7 Dec 2026.) The pages on Vercel run live searches through the engine on Render. The only saved result is one real search of 7 Dec 2026 on a fictional researcher, recorded with the Texas search on and shown read-only at `results.html?example=recorded`, linked once from Find funding, labelled on every page of that view with its date, with deadlines "as of 7 Dec 2026". It is a demonstration, not evidence of accuracy. | Owner; DR-8 |
| A2 | **Roles.** Section 3's "no other roles" is amended. The **owner** is the customer, administrator, super user and system owner. The owner may give **approved testers** a personal access code that allows a small number of live runs (a code is shown once, stored only as a keyed hash, can expire and be revoked, and has a label that is not a real name); a separate grader code can be created for the report. Codes are reserved capacity and a backup; they are not required while the open mode is on (A3). | Owner; DR-9 |
| A3 | **Open mode through the demonstration and the grading period.** Owner decision R1 (25 Nov): live searches stay open to everyone without a code through both the presentation and the grading period, so the link is publicly usable without logging in. Spend is bounded by a daily cap for searches without a code (so owner and grader codes keep working), the application budget stop and the provider-side hard limit. Codes stay as reserved capacity and a backup for graders. The grading dates are to be fixed with the instructor. | Owner; DR-9 amendment; ARCHITECTURE section 11 |
| A4 | **Limits (FR-20 and hard rule 9 extended).** Besides the per-visitor hourly limit and the daily cap: a daily cap for runs without a code, a per-code allowance, an application budget stop (refuses live runs once the recorded estimate reaches the pilot budget and offers the recorded run), and the provider-side hard spending limit set by the owner, which is the only absolute guarantee. | Owner; DR-8, DR-9 |
| A5 | **Pilot budget.** The whole pilot costs under USD 20 including spend already made; the model is fixed for the pilot (a cheaper model is out of scope); the larger repeatability check is declined; each live run screens 15 opportunities. | Owner; DR-8 |
| A6 | **Eligibility.** The recording keeps eligibility as the pipeline gives it ("Needs verification" when the notice does not say whether the institution qualifies). Checking the institution type against the structured applicant types is a next-version item. | Owner |
| A7 | **Interface.** The redesigned SIGNAL pages (two-level navigation, new logo, approved copy) were directed and approved by the owner. | Owner |
| A8 | **Governance and the course rubric.** The ITOM 6216 course rubric is binding: every agent must follow it and it overrides any earlier decision, including those in this PRD and in ARCHITECTURE.md (see ARCHITECTURE.md section 11). Nothing is committed to the project line (`main`, the release line since the owner's decision D-23 of 6 Dec 2026; `latest/main-2026-11-29` and `integration` are older branches) unless the project manager approves, the owner approves, and the change aligns with the business documents (this PRD, ARCHITECTURE.md including DR-8, DR-9 and the open-window amendment, SIGNAL_BOUNDARIES, the brand and UX direction documents and the course rubric); see `docs/BRANCH_FLOW.md`. | Owner; BRANCH_FLOW |
| A9 | **Learning Mode: planned, not built.** The owner asked for Learning Mode to be part of the product definition. It is a roadmap capability, described in section 14.1 and `docs/LEARNING_MODE.md`. It does not exist in the pilot or the demonstration. | Owner; DR-10 |

### 14.1 Learning Mode (A9): **planned, not built**
Status: roadmap item only. No part of it is implemented, tested or demonstrated, no learning or accuracy improvement has been measured, and no page, slide, report or message may imply that SIGNAL learns, improves with use or is accurate because of it. Design and costs: `docs/LEARNING_MODE.md`. Decision record: `docs/ARCHITECTURE.md` DR-10 (Proposed).

**Owner's statement (verbatim):** "FORGE SIGNAL Learning Mode is a human-in-the-loop continuous improvement capability that captures user feedback, verified corrections, and evaluation results to progressively improve the accuracy, relevance, completeness, and reliability of funding intelligence, opportunity matching, and recommendations. The technical approach for the first prototype should be feedback-driven RAG and ranking improvement, not model fine-tuning as the first step. Fine-tuning becomes an option later, once there is a substantial volume of high-quality, curated feedback data. The product's intelligence should improve from institutional use without requiring expensive model retraining after every correction."

**Functional requirements (planned).**
| # | Requirement |
|---|---|
| FR-L1 | **Capture feedback.** On each result a user can record Agree, Disagree or Missed something, with an optional short note (280 characters) and an optional suggested correction (factor, value, quote), all unverified. A feedback event is stored with the run id, the opportunity and a kind. It changes nothing by itself. |
| FR-L2 | **Verified corrections.** The owner or an admin the owner names can turn feedback into a verified correction: a rubric factor, one of its allowed values, and a quote from the stored public text that passes the quote validator. Only approved corrections can affect behaviour. |
| FR-L3 | **Evaluation results.** A held-out gold set built from verified corrections is run before and after each learning version. Recall at k, tier agreement, quote validity and cost are recorded with the number of cases and the date. |
| FR-L4 | **Human verification first.** Nothing a user types reaches a model prompt, a retrieval term list or a rubric. A person approves every correction, and every release of a learning version. |
| FR-L5 | **Versioned, auditable, reversible.** Each approved set of corrections and ranking settings is a learning version. Each run records its learning version beside the rubric version and the model. Approvals are in the admin audit. Rolling back selects the earlier version. |
| FR-L6 | **Release gate.** A learning version is not released if it lowers recall at k or tier agreement on the held-out set, or creates a higher tier than the verified one. |

**Architectural decision (DR-10, Proposed).** The first prototype is feedback-driven retrieval and ranking improvement (ranking signals, corrections as worked examples in the rubric tests; verified corrections as limited labelled context in the judging prompt only later, after a labelled evaluation). Model fine-tuning is not part of the first prototype. It stays a later option once there is a substantial volume of curated, high-quality feedback and the criteria in `docs/LEARNING_MODE.md` section 5 are met.

**Hard-rule check.** Learning Mode must never change: the rubric's tier logic (the tier stays computed by code; a rubric change goes only through the existing versioned publish gate), the quote validator, "Needs verification", the rule that fit is never shown as a percentage, the rule that SIGNAL never sends or commits anyone to anything, or the rule that researcher profiles are not stored in opportunity tables. Restricted data (SMU Policy 8.6) is not entered into feedback.

**Course rubric alignment.** Supports stakeholder readiness and iterative feedback and strategic value as a described roadmap. It is not part of the live core use case. Report and slides may say only: "Learning Mode is a planned roadmap item and is not built."
