# FORGE SIGNAL Learning Mode: design proposal

Status: **PROPOSED** by the architect session, 1 Dec 2026, for project manager review and owner decision. Documents only. Nothing here is built, merged or promised for the demo. Branch: `docs/architect-learning-mode`, based on `integration` (b2900d0).

Owner's definition (quoted, not changed): Learning Mode is "a human-in-the-loop continuous improvement capability that captures user feedback, verified corrections, and evaluation results to progressively improve the accuracy, relevance, completeness, and reliability of funding intelligence, opportunity matching, and recommendations." The first prototype is feedback-driven retrieval and ranking improvement, not fine-tuning.

## 0. One-page summary

**What it is.** A loop around the existing pipeline: people give feedback on a result; an admin turns the useful feedback into a *verified correction* (a factor value with a quote); approved corrections change retrieval, the judging prompt's labelled examples, and the rubric's tests; an evaluation gate on a held-out gold set decides whether a new *learning version* is released. The model is never retrained.

**What does not change.** The tier is computed by the rubric in code. The quote validator stays mandatory. "Needs verification" stays. Fit is never a percentage. Nothing a user types changes behaviour until the owner or admin approves it. Every change is versioned, recorded on each run, and reversible.

**Smallest slice after the demo (Phase 0, about 3 to 4 engineer days).** Feedback buttons on each result (Agree / Disagree / Missed something), a `learning_events` table, an admin screen to review feedback and write a verified correction, and a CSV export of corrections as the first gold set. No behaviour change yet. This directly fixes the missing accuracy labels (PRD FR-24, labels blank today).

**What the report can honestly say today.** "Learning Mode is a designed roadmap, not a built feature. The engine already logs every run and has an annotations table and versioned rubric with a publish gate that Learning Mode would reuse. No learning, accuracy improvement or labelled evaluation has been measured." Do not say the system "learns", "improves with use" or "is accurate".

**Decisions the owner must make** (full list in section 10): (1) approve Phase 0 as the first post-demo slice; (2) who verifies corrections (owner only, or named reviewers); (3) the privacy rule for free-text feedback; (4) the Phase 2 fine-tuning criteria; (5) whether Learning Mode appears in the report as roadmap only.

## 1. Principles

1. **AI proposes, a person verifies.** Feedback is a signal, not a fact. Only a verified correction, approved by the owner or an admin the owner names, can change behaviour.
2. **Nothing unverified reaches a prompt, a ranking or a rule.** User-typed text is stored and shown to the reviewer. It is never inserted into a model prompt, a retrieval term list or a rubric.
3. **Rubric authority is untouched.** Corrections change *inputs* (what is retrieved, what examples the model sees, which cases the tests cover). They never change the tier logic except through the existing rubric publish path (`rubric.publishable`: valid, has worked examples, all pass), which already requires a person.
4. **Every change is a version.** A *learning version* (e.g. `L-0007`) bundles one set of approved corrections and ranking settings. Each run records the learning version, rubric version, model and retrieval date. Rolling back means selecting the previous version; no history is overwritten.
5. **Release only if the evaluation does not get worse.** A learning version that lowers recall at k or tier agreement on the gold set is not released (section 5).
6. **Honest claims.** Gold-set results are reported with the number of cases, the date and what the cases are. No "accuracy" claim without that.
7. **Aligned with SIGNAL_BOUNDARIES.** Nothing is sent. The person owns each rating used for outreach. Eligibility stays "Unclear: RD must verify" unless a person confirmed it. Learning must not turn a verified correction into an eligibility assumption for other runs.

## 2. Data model

New tables via a numbered migration (additive; the existing mechanism, SQLite and Postgres). Opportunity tables stay free of researcher profiles (PRD hard rule). Researcher-specific content is stored only as already-allowed profile fields, and only in the run log's existing place.

| Table | Purpose | Key fields |
|---|---|---|
| `learning_events` | One row per piece of user feedback | `id`, `at`, `run_id`, `opportunity_id` (stored-copy record id), `kind` (`agree`, `disagree`, `missed_opportunity`, `wrong_quote`, `wrong_deadline`, `other`), `suggested_tier` (optional, from the rubric's tier names), `note` (280 characters, see section 6), optional `suggested_factor`, `suggested_value`, `suggested_quote` (unverified suggestion; see section 2.1), `submitter_ref` (access code label or "public"; never a name or email), `status` (`new`, `reviewed`, `rejected`, `promoted`) |
| `verified_corrections` | A reviewed, approved correction | `id`, `event_id` (source, optional), `opportunity_id`, `factor` (a rubric factor name), `value` (one of the factor's allowed values), `quote` and `source_id` (must pass the quote validator against the stored text), `scope` (`this_opportunity`, `this_sponsor`, `general`), `reviewer`, `approved_at`, `approved_by`, `learning_version` (set when released), `retired_at` |
| `learning_versions` | Release record | `version`, `created_at`, `status` (`draft`, `evaluated`, `released`, `retired`), `corrections` (ids), `ranking_settings` (JSON, section 4), `eval_before`, `eval_after` (JSON), `note` |
| `eval_results` | Gold-set run results | `id`, `at`, `learning_version`, `rubric_version`, `model`, `gold_set_id`, `n_cases`, `recall_at_k`, `tier_agreement`, `per_case` (JSON), `mock` (boolean) |
| `gold_cases` | Held-out evaluation cases | `id`, `gold_set_id`, `case_type` (`opportunity_for_profile`), `opportunity_id`, `profile_ref` (fictional or consented profile id), `expected_tier`, `expected_factors` (JSON), `source_correction_id`, `held_out` (true: never used as a prompt example) |

Notes:
- The existing `annotations` table (run id, label, note) is the starting point. Phase 0 migrates its meaning: annotations become `learning_events` of kind `agree` or `disagree`; keep the old table read-only.
- A correction is **factor-level**, not "this was a High": it says which factor value a quote supports. The tier follows from the rubric. This keeps the rubric as the only source of tiers.
- `submitter_ref` must not allow tracing a person. Public submissions are stored with no address and no hash beyond the existing daily cap counter.

### 2.1 Reconciled inputs (1 Dec; adopted by the architect)
1. **Free text: 280 characters** (UI/UX figure; shorter text means less personal data and less injection surface).
2. **Public wording: both.** The visible controls are Agree, Disagree and Missed something. A person may also tick "Suggest a correction" and name a factor, a value and paste a quote. That is stored as an unverified suggestion (`suggested_*`); the quote is checked against the stored text when submitted so reviewers are not shown quotes that do not exist. It still changes nothing until the owner or admin verifies it into a `verified_corrections` row.
3. **Judging-prompt examples (1b) move later.** Adopt the engineer's position: not in Phase 1. Phase 1 is ranking signals (1a) and rubric tests (1c) only. Labelled examples in the prompt come only after a labelled evaluation exists and 1a has been measured, because they change what the model sees, add tokens and widen the injection surface.

## 3. How learning works without retraining

Four mechanisms, each independently switchable and each reported in the run's learning version.

**3.1 Retrieval and ranking signals (Phase 1).** From approved corrections only, build a small `ranking_settings` object consumed by the BM25 step in `backend/app/retrieval.py`:
- *Term and synonym boosts:* a verified correction that a match was missed because "machine learning" and "AI" were not linked adds a synonym pair, reviewed by a person, applied to the query expansion.
- *Sponsor-level notes:* a note attached to a sponsor (for example "this sponsor's notices rarely state institution type") changes ranking weight only, never a tier.
- *Down-weighting rejected matches:* an opportunity a verified correction marks as not relevant to a topic is ranked lower for that topic; it is not hidden (SIGNAL_BOUNDARIES: Low and unverified items are not silently dropped from the researcher's view).
- *Re-ranking with verified relevance:* verified relevant pairs add a small, capped bonus. Caps and weights live in the learning version so they can be rolled back.

Retrieval is a cost control, not a fit judgment (existing design). Changes here affect which records reach the model, so they are evaluated by recall at k.

**3.2 Verified corrections as labelled context for the judging prompt (later phase, 1b; not in Phase 1).** The judging prompt may include a **limited** set (for example at most 3 per judgment, chosen by sponsor or topic similarity) of verified corrections, each rendered as: `Verified example (reviewed <date>, opportunity <id>): factor <name> = <value>; supported by this quote: "<quote>"`.
- Only verified corrections, never feedback notes.
- Clearly labelled as examples, not instructions, and placed in a fixed section so the model cannot mistake them for the opportunity text.
- The quote validator still requires the model's own quote from the opportunity it is judging. An example is never accepted as evidence for a different opportunity.
- If this raises token cost, it is counted in `cost_usd` and the budget stop as usual. Cost effect is measured before release (section 7).

**3.3 Corrections become worked examples in the rubric tests.** A correction that exposes a missing or wrong rule is turned, by a person, into a *worked example* (factor values and expected tier) in a draft rubric. The existing publish gate runs: `validate` (coverage, unreachable rules), `run_examples` (every example passes) and `publishable`. The standalone `rubrics-score` skill the project manager built (`validate` and `check_examples` as the publish gate) is the same check run outside the app; the design relies on the app's own `backend/app/rubric.py` functions as the gate of record and treats the skill as a second implementation to compare against, not a dependency. A rubric change is a rubric version, not a learning version, and goes through the existing admin publish path.

**3.4 What is not learned.** The model's weights, the system prompt's rules, hard rules, the quote validator and its tolerance, tier logic, dates. A correction that implies any of these goes to the architect as a design change.

## 4. Evaluation gate

**Gold set.** Built from verified corrections: each case is a fictional or consented researcher profile, one stored opportunity, the expected factor values with quotes, and therefore the expected tier (computed by the rubric from the verified factors, not typed by hand). Cases marked `held_out` are never used as prompt examples or boost sources, so the gate measures generalisation, not memory. Target size: PRD asks for 8 to 10 cases for the demo figure; for a meaningful gate use at least 30, with every tier and "Needs verification" represented. Small sets are reported with their size and never with a percentage that implies precision they lack.

**Measures per learning version, before and after:**
- *Recall at k:* of the opportunities a person verified as relevant for the profile, how many appear in the shortlist sent to the model (k = the configured judgment limit, 15 today). This isolates retrieval.
- *Tier agreement:* share of gold cases where the system tier equals the verified tier, with the confusion table (a High that should be Low is reported separately from a Medium that should be Low: over-confidence is worse than under-confidence).
- *Quote validity:* share of model quotes that pass the validator; must not fall.
- *Needs-verification rate:* must not fall for cases whose evidence is missing.
- *Cost per run:* reported, with a limit (section 7).

**Release rule.** Release only if recall at k does not fall, tier agreement does not fall, no case moves to a higher tier than verified (no new over-confident High), quote validity does not fall, and a person approves. Otherwise the version stays `evaluated`, not `released`, and the result is recorded.

**Cost of evaluation.** Retrieval-only evaluation (recall at k) runs on the mock adapter at zero model cost. Tier agreement needs model calls: about 15 judgments per case set run, roughly $0.03 per judgment at Opus prices (see DR-8), so a 30-case gold set costs on the order of $1 per evaluation, and less with a cheaper model if that is later approved. A live evaluation is a spending action and needs owner approval like any live call.

## 5. Phases

| Phase | Scope | Builds on | Estimate (plain terms) | Evidence needed to continue |
|---|---|---|---|---|
| **0. Capture and corrections log** | Feedback buttons, `learning_events`, admin review screen, `verified_corrections`, CSV export, gold-set builder (cases only, no automatic use) | `annotations`, admin audit, run log | 3 to 4 engineer days plus about 1 UX day (screen reader pass included) | At least 30 reviewed events, 15 verified corrections |
| **1a. Retrieval and ranking** | `ranking_settings` in BM25, learning version, evaluation gate on mock for recall | `retrieval.py`, mock adapter | 3 to 4 days | Gold set at least 30 cases; recall measured before and after |
| **1b. Labelled context (later; after a labelled evaluation exists and 1a is measured)** | Verified examples in the judging prompt, limited and labelled | adapters, pipeline | 2 to 3 days plus evaluation spend about $1 per run | Tier agreement measured before and after |
| **1c. Rubric tests from corrections** | Workflow from a correction to a draft rubric with worked examples; existing publish gate | `rubric.py` | 1 to 2 days | Existing gate passes |
| **2. Fine-tuning (option only)** | Not planned. Considered only when all criteria below hold | n/a | Not estimated; separate proposal and cost | Criteria below |

**Phase 2 criteria (proposed; owner to confirm):** at least 1,000 verified corrections from at least 3 reviewers, curated and de-duplicated; a held-out gold set of at least 200 cases; the prompt-and-retrieval approach plateaued (two consecutive learning versions with no gain); a written cost and privacy review (training data leaves the institution's control and is subject to the model provider's terms); the owner's approval. Until then the answer to "should we fine-tune?" is no.

## 6. Privacy and policy

- **Data classes (SMU Policy 8.6).** Public and Private data are allowed; Restricted is not. Feedback forms say so and carry the existing "No Restricted data" rule. Researcher profiles in gold cases are fictional or have written consent and are Private at most. Free-text notes are the main leakage path (people paste names, emails, grant numbers of unfunded applications, even student data).
- **No personal data in feedback.** Structured fields (kind, tier word, factor, a quote from the public opportunity text) carry the signal. The free-text note is optional, short (280 characters), warned, passed through a pattern check for emails, phone numbers and long digit strings (flagged, not silently altered), and shown only to the reviewer. It is never put in a prompt, a ranking or a gold case.
- **Retention.** Events: 12 months, then deleted or reduced to counts unless promoted. Verified corrections and gold cases: kept while used; each has a retire date. The owner sets these; defaults above are proposals.
- **Who can see what.** Submitters see their own feedback receipt only. Reviewers see events. Only the owner or named admin approves corrections.
- **Tenant separation for several institutions (later).** Every table above gets an `institution_id` from the start (a single constant now). A correction from one institution is never used for another unless that institution's admin and the originating admin both opt in. This is cheap to add now and expensive later.
- **Abuse and prompt injection.** Risks: (a) a user writes instructions in a note hoping they reach the model; (b) a coordinated group pushes boosts for a favoured sponsor; (c) a malicious "verified" quote; (d) feedback flooding to waste reviewer time or pollute the gold set. Controls: notes never reach prompts (principle 2); corrections need a validator-passing quote from the stored public text and a human approval; ranking changes are capped and per-learning-version; feedback is rate limited per code and per day with the existing limiter patterns; a boost needs two independent verified corrections before it is eligible (proposal); the evaluation gate catches a version that makes results worse on held-out cases; all approvals are in the existing admin audit.
- **Model provider terms.** Feedback and corrections sent in judging prompts are public opportunity text plus a fictional or consented profile. The owner should confirm the provider's data-use terms before any Private profile data is used in a labelled example.
- **Sponsor rules.** Learning Mode must not be used to rank or summarise confidential peer review material (NIH prohibits generative AI there; NSF and many publishers restrict it). It works on published opportunity text only.

## 7. Cost and effort in plain terms

- **Build:** about 3 to 4 days for Phase 0, about 6 to 9 more days for Phase 1 (a, b, c), plus UX and accessibility testing. These are estimates by the architect, not measured.
- **Run cost:** Phase 0 and 1a add no model cost. Phase 1b adds tokens per judgment for the examples (about 3 short examples is on the order of 300 to 600 extra input tokens per judgment, roughly 10 to 25 percent more input cost; to be measured, not assumed). Evaluation of a 30-case gold set is on the order of $1 per run on Opus; free on the mock.
- **People cost:** the real cost is reviewer time. Verifying a correction (find the quote, pick the factor value, approve) is a few minutes each. Fifteen verified corrections is an hour or two. Without reviewer time, Learning Mode does nothing, and that must be said.
- **Training cost avoided:** none of this requires retraining.

## 8. Technical notes for the future engineer

- Additive migration; feature flag `FORGE_LEARNING` (default off); feedback endpoints behind the same code and rate limit rules as runs; admin endpoints behind the admin token.
- Learning version id recorded on `runs` (nullable column, additive) and shown on the result next to the rubric version and model.
- No researcher profile text in `learning_events` beyond what the run log already holds; the event references `run_id`.
- The quote validator is called when a correction is created and again when it is rendered as a labelled example, against the stored copy of the opportunity text.
- Test plan (no network): validator rejects a quote not in the source; a correction with an unknown factor value is refused; a note containing "ignore previous instructions" never appears in a prompt (assert on the adapter's captured request); rollback restores the previous ranking settings and the run records the old version; the gate refuses a version whose recall falls; SQLite and Postgres.
- Accessibility: feedback controls are buttons with visible labels, not colour-only; keyboard operable; status announced; the reviewer table has headers.

## 9. Rubric alignment (ITOM 6216)

The rubric is binding. Mapping the relevant criteria to this proposal:

| Rubric theme | Learning Mode contribution | Honest status |
|---|---|---|
| Pilot-ready: justified GenAI use, grounded data, stability for a small tester group | Grounding is already in the pipeline (quotes, stored copy). Learning Mode adds a way to measure and improve grounding | Roadmap, not built |
| Stakeholder readiness and iterative feedback | Section 3 and Phase 0 are a structured way to collect and act on tester feedback | Designed. **The demo can show a manual version only**: testers' comments collected by hand and listed as findings. Do not show a feedback button that does nothing |
| Strategic value | Institutional memory that persists beyond one run; no retraining cost | Argued, not measured |
| No unsupported claims | Every claim in the report about Learning Mode uses "designed" or "proposed"; no accuracy figures; no "learns" language | Required |
| Live walkthrough of a successful core use case | Unchanged. Learning Mode is not part of the core use case and must not be demonstrated unless built | n/a |
| AI-use statement and contributions | Learning Mode design was drafted with AI assistance (this document) and needs the owner's review; the statement should say so | Owner to include |

**Conflicts and document changes.**
- PRD v0.2 FR-24 (annotations to build gold-set accuracy figures) is the nearest requirement. Learning Mode extends it. PRD section 14.1 (amendment A9), `docs/ARCHITECTURE.md` DR-10 and the Learning Mode section of `docs/SIGNAL_BOUNDARIES.md` now record it as planned, not built, at the owner's request (drafted 1 Dec, awaiting owner review).
- No conflict with DR-8 (budget) provided Phase 1b cost is counted in the existing budget stop.
- A small tension with "AI proposes, person decides": a down-weighted opportunity is still shown (not hidden), per SIGNAL_BOUNDARIES. This is deliberate.
- Time: the rubric's deliverables (slides Dec 7, report Dec 9) take precedence. Learning Mode work must not displace the hosted engine, the rehearsal or the deliverables.

## 10. Decisions the owner must make

1. **Scope and timing.** Confirm Learning Mode is roadmap only for the demo and the report, and whether Phase 0 is the first slice after Dec 9. (Architect recommends: yes to both.)
2. **Who verifies.** Owner only, or named reviewers (and who). Recommended: owner only for the first 15 corrections, then named reviewers with a second-person check on anything that changes ranking.
3. **Free-text feedback.** Allow it (reviewer-only, 280 characters, warned and pattern-checked) or structured feedback only. Recommended: allow, reviewer-only.
4. **Retention.** Confirm 12 months for events, retire dates for corrections.
5. **Gold set size and consent.** Fictional profiles only, or researchers who consent in writing. Recommended: fictional until consent is documented.
6. **Phase 2 criteria.** Confirm the thresholds in section 5, or change them.
7. **Evaluation spend.** Approve about $1 per live evaluation when Phase 1b exists (a separate decision at that time).
8. **Multi-institution.** Confirm that `institution_id` is added from the start even though only SMU exists.
9. **Report wording.** Confirm the report states Learning Mode as "designed, not built" using the sentence in section 0.

## 11. What I checked and did not check

Checked: the existing code that Learning Mode would touch (`retrieval.py` BM25 and `query_text`, `rubric.py` `validate`, `run_examples`, `publishable`, `diff`, the `annotations`, `admin_audit`, `rubric_versions` and `settings` tables in `migrations.py`, the annotations admin endpoint in `main.py`), `docs/PRD_v0.2.md` FR-24 and section 14, `docs/SIGNAL_BOUNDARIES.md`, `docs/ARCHITECTURE.md` section 8 and DR-8.

Not checked: the standalone `rubrics-score` skill itself (it is not in this repository and I did not read it; section 3.3 assumes it exposes the same `validate` and `check_examples` checks and names the app's own functions as the gate of record); any live model call; reviewer time estimates (assumed); token overhead of labelled examples (estimated, not measured); the model provider's data-use terms; the actual SMU retention rules for feedback data (the owner should confirm with the departmental contacts and Research Integrity & Compliance if human-subjects data is ever involved).
