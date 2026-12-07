# Technical documentation for reviewers

Source text for the public page `technical.html` (heading "Technical documentation for reviewers"; link label in the footers and on About: "Technical documentation"; in the marketing header since 6 Dec 2026: "For reviewers"; names decided by the owner, 5 Dec 2026). Written for an IT reviewer (for example OIT) who is not a developer. Prepared 5 Dec 2026 for reviewers and revised 7 Dec 2026 for the version that reads its sources at search time with the Texas web search switched on; checked against `main` at commit `2d8fdba`. Every statement below points to a file or a document in the repository, or is dated and attributed to the owner or the project team. Anything that could not be confirmed is marked **Unknown** or **Not decided**. Nothing here is an accuracy claim.

> **Prompt and rubric are public.** The exact prompt (section 4) and the fit rubric (section 5) are published here with the written permission of the customer whose method they are (given by the owner in chat, 5 Dec 2026). The repository is public, so both files, `backend/app/adapters/base.py` and `backend/rubrics/default.json`, were already readable there.

## 1. Summary and data flow

FORGE SIGNAL helps a university research office screen public funding opportunities against a researcher's stated research areas. At the moment of each search it reads the public Grants.gov listings, a short list of funder pages chosen by the research office, and pages found by a web search of Texas state sites (the AI finds the pages, code reads them), shortlists the records with plain word matching over a registry knowledge base, re-reads the top 15 official pages live, asks an AI model (Claude) to report a few factual factors from the notice text with exact quotes, checks every quote against the source text in code, and then a fixed rubric in code turns the checked factors into a rating and a calendar. The AI proposes. Code computes the rating and the dates. A person reviews and decides. Nothing is sent to anyone and nothing is submitted anywhere.

```
Grants.gov (public)   Funder pages (10, chosen by   Texas web search (AI finds pages on
                      the research office)           texas.gov and txdot.gov, code reads them)
      \                     |                        /
       \   read at the moment of each search        /
        v                    v                       v
 Researcher (browser) ---> Engine (Render) <--- Static pages (Vercel)
 types research areas        |
                             | 1. keep records that close inside the window; pages without a date stay "Not stated"  [code]
                             | 2. rank by word matching (BM25), keep top 15                                          [code]
                             | 3. for each: ask Claude for factor values + quotes                                    [AI]
                             | 4. check each quote exists in the source text                                         [code]
                             | 5. rubric turns checked factors into a tier                                           [code]
                             | 6. dates, calendar, exports; write the run log (Neon Postgres)                        [code]
                             v
                  Rated list with quotes, "Needs verification" where unknown
                             v
                  A person (the research development officer) reviews
```

## 2. Components, where they run, what data they hold

| Component | Where it runs | What it holds | Source |
|---|---|---|---|
| Static pages (HTML, CSS, JavaScript) | Vercel (`https://forge-signal.vercel.app`, project `forge-signal-preview`, as stated by the project manager, 7 Dec 2026); the GitHub Pages addresses only redirect there (`.github/workflows/deploy.yml`, `README.md`) | No user data. Every result comes from a live search, except one saved real run (the recorded walkthrough, section 9). `config.js` holds the engine address | `public/signal/`, `README.md` |
| Engine (FastAPI, Python) | Render service (free plan, Python 3.14), deployed by the owner; it runs the version last deployed, which can be older than the code on `main` described here until the owner redeploys (as of 7 Dec 2026) | Nothing on disk that matters; settings and the log are in the database. The model key is a server environment variable | `backend/app/`, `docs/DEV_SETUP_CHECKLIST.md` |
| Database | Neon Postgres, free plan, schema version 3 (as of 5 Dec 2026); SQLite file when run locally | Run log, access-code hashes, settings, audit trail. An earlier stored copy of Grants.gov (1,356 records, ingested 4 Dec 2026) is still in the database but searches no longer read it | `backend/app/migrations.py` |
| AI model | Anthropic API (Claude), called by the engine with the owner's key | Receives the notice text and the researcher's typed research areas for each judgment (see section 6) | `backend/app/adapters/claude.py` |
| OpenAlex (researcher lookup, optional) | Public API called by the engine | Receives a researcher's name only when a client calls the lookup API (`POST /api/pi/search`); no page uses the lookup | `backend/app/sources/openalex.py` |

**Software the engine uses** (`backend/requirements.txt`, minimum versions only, nothing pinned): FastAPI (web framework), Uvicorn (server), openpyxl (Excel files), httpx (calls to Grants.gov and OpenAlex), the Anthropic Python SDK (model calls), psycopg (Postgres), pytest (tests). Versions resolved where the tests ran on 5 Dec 2026: FastAPI 0.165.0, Uvicorn 0.54.0, openpyxl 3.1.5, httpx 0.28.1, Anthropic SDK 2.14.0, psycopg 3.3.9, on Python 3.13.18. The hosted engine builds the newest versions at deploy time (Python 3.14 reported), so its exact versions are **Unknown** until read from the host.

**Data classes (SMU Policy 8.6).** The pages tell users not to enter Restricted data. The opportunity and funder-page text is Public. The research areas a user types are Private at most. The notice shown to users says: "Runs, inputs and calendars are logged for the pilot report, kept for 90 days, then archived. Only the administrator can see them. Do not enter restricted data." (`NOTICE` in `backend/app/db.py`).

**What leaves SMU systems.** SMU does not host this system. The engine, database and pages are on third-party services (Render, Neon, GitHub). For each search, the notice or page text and the user's typed research areas go to Anthropic's API, and the research areas also go to Anthropic's web-search tool in the Texas search, which queries the web. The engine reads Grants.gov and the funder and Texas pages from Render; the pages are served by Vercel. The researcher lookup is an API only (`POST /api/pi/search`, which sends a name to OpenAlex); no page calls it. Nothing else is sent to third parties. The pages load no third-party scripts, fonts or images; their only external references are links to grants.gov and the configured engine address (checked by searching `public/signal/` on 5 Dec; not re-checked after the 6 Dec redesign).

## 3. Live data pipeline: how a search works, step by step

**Where it runs.** The pages are static files on Vercel. Every search goes from the browser to the engine on Render, which holds the model key, the access codes, the daily limits and the run log. Render accepts browser requests only from the listed page addresses (`FORGE_CORS_ORIGINS`), never from any site. The free Render instance sleeps when idle, so the first request after a quiet period can take about 50 seconds longer.

**What a search reports.** A live response carries the run ID, the results, the counters, what each source returned (`source`) and when the search finished (`retrieved_at`). When the engine reports them, it also names each page that could not be read (`source_failures`) and when the Grants.gov list was read (`source.grants_gov_listed_at`). Until then the pages show the count of unread pages and say the list was read in the 15 minutes before the search. Results shows all of this under Data retrieval status.

| Step | What happens | Code or AI | Why | Source |
|---|---|---|---|---|
| 0 Sources, read at search time | **Grants.gov:** the engine lists the posted opportunities from the public Grants.gov API (`search2`, 500 rows per page; the list is kept in memory for 15 minutes) and reads the full notice text (`fetchOpportunity`) of the records that close inside the window, nearest deadline first, up to 250 records (`max_detail_fetches`). **Funder pages:** the text of each page on the research office's list (`backend/funders.json`: 10 foundation pages, text cut at 30,000 characters; only 1 has a deadline a person entered, otherwise the deadline stays "Not stated"). **Texas web search (off in the grading version):** a separate Claude call with the provider's web-search tool, limited to texas.gov and txdot.gov and to 3 searches, finds up to 8 pages and the code reads them; it starts first and runs while the other sources are read, and the engine waits at most 150 seconds for it before dropping its pages. A page or record that cannot be read is a recorded failure; a Grants.gov outage fails the search and refunds the tester's allowance. The earlier stored copy (`scripts/ingest.py`, `POST /api/admin/ingest`) is no longer read by searches | Code; the Texas search uses AI to find pages | Grants.gov keyword search was measured as too weak for narrow research terms, so the whole list is read and filtered in code; there is no free feed of foundation or Texas opportunities, so a person chooses the funder pages and an AI web search finds Texas pages | `backend/app/sources/live.py`, `grants_gov.py`, `funder_list.py` |
| 1 Window grouping | The deadline window is a grouping, not a gate: every stored record is ranked, and results are grouped as inside the window, later, and rolling or not stated. Dates and "days to deadline" are computed here, never by the AI. The 14-day lead time is not a filter: it only sets internal deadlines and the "decide now" list in the calendar [[CONFIRM against the merged code]] | Code | Dates must be exact; rolling programs must not vanish | `grants_gov.shortlist`, `backend/app/store.py` [[CONFIRM]] |
| 2 Retrieval | BM25 ranking (K1 1.5, B 0.75). It indexes each notice's title (counted 3 times) and its description plus eligibility text. The query is only the researcher's research areas. Words are lower-cased and lightly stemmed (a fixed suffix list, not a standard stemmer); common words and funding boilerplate are dropped; two-letter field names such as AI and ML count only when typed in capitals. Records that share no word with the research areas are never sent to the model and are counted in the result (`no_term_overlap`). Each distinct query term counts once. The top 15 go forward (`max_judgments`). Ties go to the nearer deadline | Code | A cost control: the model is paid per call, so calls go to the most plausible records. It is not a judgment of fit. Known limit: synonym-only matches are missed by design | `backend/app/retrieval.py`, `pipeline.rank_candidates` |
| 3 Judging | For each shortlisted notice the engine sends the prompt in section 4. Calls run in parallel (default 8 workers, at most 16; at most 16 model calls at once in the whole server). A judging deadline of 90 seconds applies; calls not finished are recorded as failed and not waited for. A bad answer is retried once. If every call fails the run is reported as failed and the user's allowance is refunded when nothing was spent | AI | Reading free text and finding the supporting sentence is what the model is for | `pipeline.run_match`, `adapters/base.py` |
| 4 Quote validator | Every quote must appear in its source text (case, spacing and curly quotes ignored) and be at least 12 characters. A quote that fails is discarded and counted. A factor whose evidence is required but has no valid quote falls back to a conservative value (for example `centrality` becomes `none`), so an unsupported claim can never raise a rating. Eligibility with no valid quote becomes "Needs verification" | Code | Hard rule: no claim without evidence. Limit: it proves the quote exists in the source, not that the quote supports the claim; that is the reviewer's job | `backend/app/validator.py` |
| 5 Rubric tier | The checked factor values go through the rubric's rules (section 5). The first matching rule sets the tier; cap rules can lower it. "Excluded" results are kept in the log and not shown | Code | The method is the customer's and must be repeatable | `backend/app/rubric.py` |
| 6 Calendar and exports | Deadlines, internal deadlines, groupings and the action list are computed in code; exports are `.ics` and `.xlsx`, with leading `=`, `+`, `-`, `@` escaped | Code | Dates and spreadsheets must not depend on the AI | `calendar.py`, `exports.py` |
| 7 Logging | The run (input, model, rubric version, tokens, cost estimate, timing, status), each source (hash only), each match, each citation (valid or not), each failure | Code | Audit and cost control | `backend/app/store.py`, `db.py` |

## 3b. The knowledge base and its limits

**What this is, in plain words.** SIGNAL is retrieval-grounded over a registry of official sources. The knowledge base is (1) a dated stored copy of Grants.gov in the database (posted and forecasted records, all closing dates, with full notice text; [[CONFIRM: N records, ingested on <date>]]) and (2) the funder pages on the research office's list (`backend/funders.json`) [[CONFIRM: stored or read live; number of entries]]. A search ranks the whole knowledge base against the research areas, takes the top 15, re-reads those 15 official pages live so the model judges fresh text, and validates every quote against the text the model was given. If a live re-read fails, the stored text is used and the result says it came from the stored copy and when it was retrieved. [[CONFIRM: setting `FORGE_RETRIEVAL`, value used for grading]]

**Coverage rules:** the deadline window is no longer a gate. Records are grouped as inside the window, later, and rolling or not stated. Forecasted records are included. [[CONFIRM against the merged code]]

**Open web search:** none. The Texas web search is off. Texas agency pages enter only as registry entries chosen by the research office.

**Limits:**
- Ranking is word matching (BM25) [[IF C SHIPS: with up to 20 related terms proposed by the model once per search, shown on the results page and never used as evidence]]; there is no semantic or vector search.
- The registry covers only the sources the research office has listed; a page that blocks automated readers or is not a web page is a recorded failure and contributes nothing.
- The stored copy is only as fresh as its last ingest ([[CONFIRM: date]]); the live re-read of the top 15 limits the effect, and every result shows its retrieval time.
- Retrieval quality: recall at 15 on the research office's own list of known-relevant opportunities was [[CONFIRM: n of N, date]]; a frozen 6-query check gave recall at 10 of 0.26 (old ranking) and 0.75 (BM25). No accuracy figure exists.

**What SIGNAL does not claim:** completeness of the funding landscape, semantic search, or accuracy. The controls against hallucination are the quote validator, the conservative defaults, "Needs verification" and human review, not a measured result.

## 4. The prompt

The engine builds the system prompt from the rubric, so the prompt always lists the rubric's current factors. This is the exact system prompt the engine sends for the default rubric (rendered from `build_factor_system` in `backend/app/adapters/base.py` and `backend/rubrics/default.json` on 5 Dec 2026):

```text
You assess whether a researcher fits a funding opportunity, for a university research-development office.
Use ONLY the provided sources. Never use outside knowledge. Never invent text.
You do NOT decide the overall rating. You report factual factor values, each backed by an exact quote.

Report these factors:
- centrality: Is the investigator's established science in the opportunity's scope? One of: central = Core of the program scope; partial = Overlaps part of the scope; adjacent = Scientifically next to the scope; none = Not in scope
- repositioning: What must change for the investigator to compete? One of: none = Nothing; framing = Sponsor-specific framing; partner = A partner, topic or application bridge; stretch = The science would be stretched
- pi_can_lead: Can the investigator lead or be central? One of: yes = Yes; no = No
- career_stage_excluded: Does the sponsor restrict to a career stage the investigator is not in? One of: yes = Yes; no = No
- positioning_violation: Does it break a profile positioning rule (e.g., cancer with no mechanism bridge)? One of: yes = Yes; no = No

Also report eligibility as one of: Eligible, Not eligible, Needs verification.
If the sources do not state eligibility, you MUST answer 'Needs verification'. Never guess it.
Every quote must be copied EXACTLY, character for character, from one source. If you cannot find
supporting text for a factor, return an empty citations list for it rather than inventing a quote.
Never use percentages or numeric scores. Never call a named person non-competitive.

Return one JSON object only:
{"factors": {"<name>": {"value": "<one allowed value>", "citations": [{"quote": "...", "source_id": "..."}]}},
 "eligibility": "...", "eligibility_citations": [{"quote": "...", "source_id": "..."}], "rationale": "one or two plain sentences"}
```

**The message for each opportunity** (`build_prompt`): the question, then the sources, each labelled with its source id. The default question is "Does this researcher fit this opportunity, and is the researcher's institution eligible?" (a user cannot make it longer than 1,000 characters).

```text
<question>

SOURCES:
[source_id: https://www.grants.gov/search-results-detail/<record id>]
<notice description>

<notice eligibility text>

[source_id: researcher-profile]
Career stage: <stage>.
Established research areas: <area 1>; <area 2>.
Positioning rule: <rule>
```

**In plain words.** (1) The model is told to use only what is provided and to invent nothing. (2) It is told it does not decide the rating, only reports facts. (3) Each factor has a fixed list of allowed values, built from the rubric. (4) Every claim needs an exact quote, and an empty list is allowed when there is none. (5) If eligibility is not stated, the only allowed answer is "Needs verification". (6) No percentages or scores, and no judging of a named person. (7) The answer must be one JSON object; anything else is rejected, retried once, then recorded as a failure. The engine never sends the rubric's rules (which factor combination gives which tier) to the model, so the model cannot aim for a tier.

**A second, older prompt exists** for the "pasted sources" path (`adapters/base.py`, `SYSTEM`). It asks the model for High/Medium/Low, eligibility and citations directly. It is not used by live searches against Grants.gov. **Unknown:** whether the pasted-sources path is reachable from the published pages; the API accepts it.

**Model and settings.** The hosted engine uses the Claude adapter on the owner's own provider key (as of 5 Dec 2026). The model name is `FORGE_MODEL`, default `claude-opus-5-5`; the value set on the hosted service was not confirmed; maximum output 3,000 tokens; up to 6 automatic retries on rate limits; 120-second timeout; effort level unset unless the server sets `FORGE_EFFORT` (`adapters/claude.py`). The model's weights are not changed or trained by this project.

## 5. The rubric and how it is versioned

The rubric is a JSON file (`backend/rubrics/default.json`), not code. It has five factors, five tiers and ordered rules. The first "decide" rule that matches sets the tier; "cap" rules can only lower it.

| Rule | When | Tier | Display word |
|---|---|---|---|
| R1 | `career_stage_excluded` = yes | Excluded | not shown |
| R2 | `centrality` = none | Excluded | not shown |
| R3 | `repositioning` = stretch | Excluded | not shown |
| R4 | `centrality` = adjacent | Conditional | Low |
| R5 | central, no repositioning, `pi_can_lead` yes | Direct | High |
| R6 | central, no repositioning, `pi_can_lead` no | Very strong | High |
| R7 | central, repositioning = framing | Very strong | High |
| R8 | central, repositioning = partner, `pi_can_lead` yes | Very strong | High |
| R8b | central, repositioning = partner, `pi_can_lead` no | Strong | Medium |
| R9 | `centrality` = partial | Strong | Medium |
| C1 (cap) | `positioning_violation` = yes | at most Conditional | Low |

**Versioning.** A rubric's version is a 12-character hash of its content, recorded on every run, so any result can be traced to the exact rules that produced it. Before a changed rubric can be published it must pass checks in code: every combination of factor values must get a tier (no gaps), no rule may be unreachable, and its worked examples (six today) must give their expected tiers (`rubric.validate`, `run_examples`, `publishable`). Published versions are stored in `rubric_versions`; the previous one is archived, not deleted.

**Eligibility is never part of the tier.** It is shown separately and defaults to "Needs verification".

## 6. Controls

| Control | What it does | Source |
|---|---|---|
| No login for visitors | The pages are public. There are no user accounts | `docs/PRD_v0.2.md` |
| Admin | Admin endpoints need the `X-Admin-Token` header. If no token is set the admin is disabled. On a hosted database the token must be at least 32 characters or the admin is disabled. The comparison is constant-time | `main.py` |
| Access codes (optional) | A code is a random token shown once. Only a keyed hash (HMAC-SHA-256 under a server secret) is stored. A code has an allowance, an expiry and can be revoked. Wrong guesses are throttled (20 failures per hour per address). One search at a time per code. The owner can turn the requirement off for the demo window; a code that is sent is still honoured | `backend/app/access.py`, `docs/ARCHITECTURE.md` DR-9 |
| Limits | Built-in defaults: 3 runs per hour per visitor, 12 per day in total, 4 per day without a code, 15 model judgments per run, researcher lookups 20 per hour and 200 per day. The hosted site uses the owner's own settings, which are not published here. When a limit is reached the page says which one and keeps the entries; the public-cap message states the daily number from the setting and that the count restarts at 18:00 Central, and the messages say that additional searches can be requested through the ITOM 6216 course | `db.py` `DEFAULT_SETTINGS`, `main.py` |
| Budget stop | The engine estimates each run's cost from reported token usage and refuses new runs when recorded spend plus reserved runs reaches the pilot budget (USD 12.00 as of 5 Dec 2026). It counts only runs in this database | `docs/ARCHITECTURE.md` DR-8 |
| Provider spending limit | A hard monthly spending limit is set by the owner in the AI provider's console (set 4 Dec 2026; owner's statement, not verified by the project team), and the account is prepaid. The amounts are not published. The application budget is a second guard. The key belongs to the owner's personal provider account | Owner's statement, 4 Dec 2026; not verified by the project team |
| Model key | Read only from the server environment. Never sent to the page, never returned by the API, never written to the log | `adapters/claude.py` |
| Request size | Public POST bodies are capped at 400,000 bytes (413 above; 411 if no length) | `main.py` `MAX_BODY_BYTES` |
| Per-address limits (status) | The application reads the visitor's address from a fixed position in the hosting provider's proxy chain (`FORGE_TRUSTED_PROXY_HOPS`) and uses it only to compute a salted, shortened code for the hourly limit and for checking that a run belongs to the visitor who made it; the address itself is not stored. The release branch contains this logic and its instructions. The limits that bound the spend do not depend on addresses: the public daily cap, the overall daily cap, the budget stop and the provider's spending limit | `main.py` `client_ip`, `docs/ARCHITECTURE.md` (client address row) |
| Not done in the code | Security headers: the release branch adds nosniff, no-referrer, X-Frame-Options DENY and a Permissions-Policy on every response of the engine, no-store caching on private endpoints, and a **report-only** Content-Security-Policy (it blocks nothing and has no report endpoint). There is no HSTS from the application. These apply to the hosted engine after the owner's redeploy (as of 5 Dec 2026 the hosted engine did not yet send them), and not to the GitHub Pages copies, which GitHub serves. There is no lockout or delay for wrong admin tokens (the long random token is the protection). The rate limiters live in the server's memory: they reset on restart and are not shared between server processes (the demo runs one). The text typed by the public is not scanned for Restricted data. There is no encryption at rest beyond what the database host provides. Dependencies are not pinned (minimum versions only, no lock file), so the host builds the newest versions at deploy time | the engineer's notes (not in the repository), `backend/requirements.txt` |
| CORS | Cross-origin calls are allowed only for addresses listed in `FORGE_CORS_ORIGINS`; none if empty | `main.py` |
| No third-party requests from the pages | See section 2 | `public/signal/` |
| Output safety on pages | Result text is inserted as text, not HTML; result links only open `https://www.grants.gov/` addresses; spreadsheet exports escape formula characters | `public/signal/app.js`, `exports.py` |
| Visitor address | The address (read from the connection, or from a trusted proxy header only when `FORGE_TRUSTED_PROXY_HOPS` is set) is turned into the first 16 hexadecimal characters (64 bits) of SHA-256(address + server secret) and only that is stored, to count limits and to check that a run belongs to the visitor who made it. The raw address is not stored by the application. If no secret is set the code falls back to a fixed public string; the secret is set on the hosted engine (as of 5 Dec 2026) | `main.py` `visitor`, `client_ip`. The hosting provider's own request logs are outside this project's control |
| Retention | Runs are marked archived after 90 days when the administrator runs the retention action (`POST /api/admin/retention/run`). **Archiving hides a run from the normal list; it does not delete it.** No automatic deletion and no scheduled retention job were found in the code | `db.archive_older_than`. **Not decided:** deletion at teardown (section 11) |
| What a run stores | The research areas typed (up to 4,000 characters), the model name, rubric version, timing, token counts, matches, citations and failures. There is no researcher-profile table, but the typed text is stored as sent, and quoted fragments of it are stored in the match and citation records, for the retention period (so "the profile is never stored" would be wrong). The pages no longer ask for an email recipient: the funding brief is copied or downloaded in the browser. The engine's `/api/runs/{id}/email` endpoint remains and would store a recipient if called directly; it never sends email | `db.py`, `migrations.py` |

## 7. Claude spend and spend per search

These are measurements from 7 searches, not a price or a promise.

**Terms used here.** A *judgment* is one AI assessment of one announcement; a full search makes up to 15. *Tokens* are the small pieces of text the AI reads (input) and writes (output); the provider charges per million of each. A *reserved run* is a search the engine has set money aside for in advance (for an access code that has not been used up yet), so that spend cannot exceed the budget. *Prepaid credit* is money the owner has paid into the provider account in advance; the account cannot spend more than that credit and the monthly limit allow.

All figures are **estimates by the engine's own run log**, from the token usage the AI provider reports for each call, on the hosted engine, dated **5 Dec 2026**, covering **7 billed runs**. The provider's console bill is the authoritative figure and the owner has not yet confirmed December spend there.

**Measured cost per search.**

| Measure | Value (5 Dec 2026) |
|---|---|
| Full searches (15 judgments each) | 6 runs measured 5 Dec 2026 without the Texas search: USD 0.446 to 0.506 each, mean about USD 0.47. One search measured 7 Dec 2026 with the Texas search on: USD 0.599 (40,919 tokens in, 21,770 out) |
| Tokens per full search | about 19,000 to 27,000 in, 17,500 to 21,000 out |
| Share of cost that is output | about 80 to 85 percent |
| One small run | USD 0.044 (3,870 in, 1,431 out), because fewer candidates were judged |
| Highest cost per judgment observed | about USD 0.034 |
| Engine time per search | 19 to 29 seconds without the Texas search (5 Dec 2026; about 42 seconds round trip). With the Texas search on, one search measured 7 Dec 2026 took 114 seconds: the Texas search 70 seconds, judging 15 seconds. The repository README gives about 2 minutes |
| Price list used | USD 4 per million input tokens and USD 20 per million output tokens for `claude-opus-5-5` (list prices cached 3 Nov 2026; the owner confirms them in the console) |
| Variation between runs | one run varies by about 10 percent |

**What scaling looks like. Illustration only, not a price quote.** The figures multiply one measured value (about USD 0.60 per search with the Texas search on, as measured once on 7 Dec 2026; about USD 0.47 without it) and assume the provider's prices and the answer length stay the same. Prices and token use can change, so treat them as a rough scale:

| Searches | Estimated cost |
|---|---|
| 1 | about USD 0.60 |
| 10 | about USD 6 |
| 100 | about USD 60 |

**What drives cost:** the number of judgments per search (up to 15, setting `max_judgments`) and the length of each answer (output is the larger part of the price). **What does not:** reading Grants.gov and the funder pages and ranking the records (steps 0 to 2 in section 3) is plain code with no model call. **The Texas web search is the exception:** it is an extra paid model call with the provider's web-search tool. **Ledger gap (7 Dec 2026):** the engine's own ledger counts a Texas call only when it finishes, by its tokens; a call that fails or is dropped is not counted although the provider may still bill it, and the provider's per-search fee for the web-search tool is never counted. With the Texas search on, the engine's recorded spend and its budget stop therefore understate the real spend; the provider's monthly limit is the true guard, and the provider's usage page is the authoritative figure.

**How the engine measures spend.** Each run's cost is the reported input and output tokens times the two configured prices. It excludes calls that were abandoned or failed, so it can slightly understate. It counts only runs in this database. For planning, the engine reserves an estimate of USD 0.035 per judgment (setting `estimated_cost_per_judgment_usd`, raised from the code default of 0.03 on 5 Dec 2026, so reservations cannot undercount; highest observed is about 0.034).

**The layers that limit spend.**

| Layer | Built-in default | Hosted value, 5 Dec 2026 |
|---|---|---|
| Runs per hour per visitor address | 3 | not published |
| Public runs per day (no access code) | 4 | not published |
| All runs per day | 12 | 12 |
| Model judgments per run | 15 | 15 |
| Per-code allowance | set when the owner creates a code | not published |
| Application budget stop (estimated spend plus reserved runs) | USD 9.00 | USD 12.00 |
| Provider-side hard monthly limit | not part of the engine | set by the owner (amount not published) |
| Prepaid credit | not part of the engine | in place (balance not published) |

**Pilot spend to date.** About USD 10 of a USD 20 pilot ceiling, estimated, not yet checked against the provider's usage page (5 Dec 2026). **Update before grading.**

**Unknown:** real December spend in the provider console (not yet confirmed by the owner). Nothing in this section is an accuracy claim about the ratings.

## 8. Technical limitations and AI-specific risks

| Risk | Mitigation | Residual |
|---|---|---|
| The model invents a fact or a quote | Quote validator discards quotes not in the source; unsupported factors fall back to conservative values; the model never sets the tier | A real quote can still be misread. The reviewer sees the quote and the source link |
| Prompt injection from notice or page text (a notice, funder page or Texas page containing instructions) | The model only returns structured values; the engine never executes anything from model output; the rubric rules and the tier are not visible to or set by the model; output is validated against a fixed schema; results are rendered as text. Funder pages are chosen by the research office; Texas search results are limited to texas.gov and txdot.gov addresses | The model could still be nudged into a wrong factor value. The reviewer checks the quote. The engine follows redirects when it reads a page and does not check where they lead. Not tested with an adversarial notice or page: **Unknown** |
| Prompt injection from the user's own typed text | The typed text is treated as the researcher's evidence and quoted back from; it cannot change the rubric or limits | Same as above |
| Over-reliance on the rating | The rating is a screening result, labelled; a person confirms every High and Medium; eligibility is never assumed ("Needs verification"); fit is never a percentage; nothing is sent by the system | Depends on users following the process |
| Missed opportunities (retrieval) | All stored records, posted and forecasted, with any closing date, are ranked, and the top 15 are re-read live; records with no shared word are still skipped [[IF C SHIPS: and related terms proposed by the model widen the match]]; synonyms are otherwise not matched | The page says so (section 3b). The registry covers only what the research office listed and the stored copy is only as fresh as its last ingest |
| Spend | Caps, budget stop, provider limit | Provider limit unconfirmed |
| Restricted data entered by a user | Warning on pages and in the notice | Nothing in code detects it |

**Technical limitations of a live search:**

- At most 15 announcements are read in full and rated per search. Others in the window are counted as not checked because of the limit.
- Grants.gov listings with no closing date are left out by default.
- Pages that cannot be read (blocked, timed out) are counted and, when the engine reports them, named. They are never filled in.
- Results stay in the browser tab only. There are no accounts and no saved searches.
- The free hosting plan sleeps when idle, which adds up to about 50 seconds to the first search.

The human boundaries are written in `docs/SIGNAL_BOUNDARIES.md`: SIGNAL never sends, submits or commits anyone to anything; never invents a deadline, eligibility rule or award amount; a person owns every outward-facing message and every rating used for outreach.

## 9. Testing and evidence

Numbers below are exact, with the date and the source. Anything not listed was not measured.

| Evidence | Result | Date and source |
|---|---|---|
| Automated tests (no network, no live model) | On `main` (`2d8fdba`): 352 passed and 5 skipped on SQLite (the 5 are Postgres-only; run by the project team, 7 Dec 2026); Postgres not run for this revision. Fakes only. They do not cover the live model's accuracy, the pages in a browser, accessibility, load, or the hosted services | 7 Dec 2026 |
| Retrieval check (no model) | Recall at 15 on the research office's own list of known-relevant opportunities: [[CONFIRM: n of N, date, which profile]]. Earlier: a frozen snapshot of 787 posted records and 6 labelled queries (one rater): mean recall@10 0.26 (old word overlap) to 0.75 (BM25); MRR 0.51 to 1.00 | `scripts/retrieval_check.py` and the recall script on `claude/registry-retrieval` [[CONFIRM]] |
| Repeatability (live, small) | One profile, 4 runs x 8 items at default effort: 7 of 8 items got the same tier every run; tiers that moved were adjacent, except one record at low effort that swung between Excluded, Conditional and Strong. The visible list changes between runs | 25 Nov 2026, `scripts/repeatability.py`. One profile and 4 runs is too small to be significant |
| Earlier recorded run | One real run on 25 Nov 2026, before the funder pages and the Texas search: 15 judgments, 21,479 input and 19,799 output tokens, estimated cost USD 0.4819 | `docs/recorded-run/` |
| Recorded walkthrough (on the pages) | One saved real search of 7 Dec 2026 for a fictional example researcher, recorded with the Texas search on: 8 results, 14 sources that could not be read, 114 seconds, estimated USD 0.599. It is a static file shown read-only, linked once from Find funding and labelled on every page; its deadlines are as of 7 Dec 2026 and it is not evidence of accuracy | `public/signal/recorded-walkthrough.json` |
| Parallel judging speed | 5 judgments sequential 46.2 s versus 11.7 s on 5 workers (one measurement) | 25 Nov 2026, `backend/README.md` |

**Honest limits.** There is **no accuracy figure**. The gold set's expected labels (`backend/evals/gold_set.json`) are blank, so the model's agreement with a human has never been scored. Ratings vary between runs of the same input. The retrieval check used one rater and 6 queries. The quote validator checks that a quote exists, not that it is relevant. No test used an adversarial notice. The quote pass rate is recorded per run in the log but no aggregate was computed for this document. Learning Mode is a planned roadmap item and is not built. (Design: `docs/LEARNING_MODE.md`.)

## 10. Accessibility status

The redesigned pages were scanned with axe-core 4.10.2 and Playwright by the project team on the 25 Nov versions of the UX branches (0 violations on the pages checked); text is inserted as text, the system font stack is used, and focus states and skip links exist (`docs/UX_IMPROVEMENT_PLAN.md`). **Not done:** a screen-reader pass and a zoom/reflow pass by a person, and a re-scan of the currently deployed pages. The target is WCAG 2.1 AA; compliance is not claimed.

## 11. Operations

| Item | Status |
|---|---|
| Hosting | Pages on Vercel; engine on Render and database on Neon, deployed by the owner (the hosted engine can lag the code on `main` until the owner redeploys); the GitHub Pages addresses redirect to Vercel (`README.md`) |
| Cold start | The engine runs on Render's free plan, which spins down after idle; Render's own notice says the first request can be delayed by 50 seconds or more (as of 5 Dec 2026), on top of a search that took 114 seconds in the one 7 Dec 2026 measurement with the Texas search on. Neon's free plan suspends idle connections; the engine reconnects (fix `2d6b311`) |
| Backups | None are configured by this project. Whatever Neon's free plan provides applies; **Unknown** what that is. Do not rely on it |
| Spend ceiling | USD 20 for the whole pilot (owner decision); the model is fixed for the pilot |
| Teardown after grading | Planned for after grades are posted; the owner decides the plan and the steps are not yet written (5 Dec 2026). Proposed: revoke access codes, remove the model key, export then delete the run log, suspend the Render service and the Neon project |
| Owner and contact | The project owner (customer, administrator, system owner). Reviewers reach the owner through the ITOM 6216 course; no email address or link is published. The footer of each page shows only the copyright line ("© 2026–2030 Shazia Yaqub."). The Render, Neon and GitHub accounts are under the owner's SMU login; the AI provider key is under the owner's personal account (as of 5 Dec 2026) |
| Refresh of Grants.gov data | Not needed by searches: they read Grants.gov at search time. The 1,356-record stored copy ingested on 4 Dec 2026 is unused |

## 12. Links

- Product requirements: `docs/PRD_v0.2.md` (amendments in section 14; Learning Mode is a planned roadmap item and is not built)
- Architecture and decision records: `docs/ARCHITECTURE.md`
- Boundaries between AI and people: `docs/SIGNAL_BOUNDARIES.md`
- Engine source: `backend/app/`; rubric: `backend/rubrics/default.json`; tests: `backend/tests/`
- Branch and release rules: `docs/BRANCH_FLOW.md`; deployment checklist: `docs/DEV_SETUP_CHECKLIST.md`
- Learning Mode is a planned roadmap item and is not built. Design: `docs/LEARNING_MODE.md`

The documents and code named on this page are in the project's public repository; it is linked on the page: https://github.com/syaqubSMU/Forge.

## Internal notes (NOT part of the page; the page builder leaves this section out)

1. **Published with the owner's permission (5 Dec 2026):** the exact prompt (section 4), the rubric (section 5) and the spend section (section 7). The repository is public.
2. **Rows that must be re-dated when the owner redeploys and the project manager's checks pass:** section 6 "Per-address limits (status)" and the security-headers sentence in "Not done in the code". Replace "has not yet been applied and verified" with the verified value and date. Do not describe how the address check can be bypassed on the public page.
3. **Still unknown, marked as such in the text:** the exact hosted model name; what Neon's free plan backs up; whether the pasted-sources path is reachable from the pages; whether Render adds HTTPS redirects or headers; the teardown steps.
4. **Figures that go stale and must be refreshed before grading:** pilot spend (section 7), hosted limit values (sections 6 and 7), stored opportunities on the hosted engine (1,356 on the last check, 5 Dec 2026), test counts (section 9).
5. **Retention wording:** "kept for 90 days, then archived": archived is not deleted and the archiving step is manual. The page must not say "deleted after 90 days".
6. **Two prompts:** the pasted-sources path uses an older prompt (section 4).
7. **No email address, no link and no secret appears in this document.** The only contact route is the course.
8. **Current mode (owner decision, 7 Dec 2026):** live sources (Grants.gov, funder pages) with the Texas search ON, speed branch `660ae74` NOT merged or deployed. **If the speed branch is merged and deployed, change:** section 3 step 0 (Texas wait 150 s becomes a 15 s budget plus 2 s grace and an optional switch `FORGE_TEXAS_SEARCH=off`; page timeout 30 s becomes 10 s; detail reads use a shared connection and 24 workers; funder pages are read at the same time as details), the engine-time and cost rows in section 7, the "Ledger gap" sentence (an abandoned Texas call becomes common), the scaling table, the diagram if Texas is switched off, and `source_concurrency` and `source_timeout_s` in the limits row. If Texas is switched off, restore the "no model call" wording in section 7.
9. **Version for when the registry retrieval (B) ships.** Every [[CONFIRM ...]] and [[IF C SHIPS ...]] marker must be replaced from the reviewed code, or deleted, before this text is published. Section 3 step 0 still describes the live sources and must be rewritten for the stored index; section 7's ledger gap disappears with the Texas search off; the diagram must show the stored index and the live re-read.
