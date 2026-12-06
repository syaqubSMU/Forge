# SIGNAL boundaries: AI & human collaboration

Source: 2026 SMU Technology Showcase, "Amazing AI: Faculty & Staff", slide "AI & Human Collaboration". These boundaries govern every SIGNAL workflow and interface.

> Humans are essential for setting the oversight, validation of information and direction, ethical guardrails.

## Where AI helps most
AI excels at speed, volume, and first-pass analysis, synthesis where speed is of essence.

- **Rapid synthesis:** summarizes NOFOs, policies, reports, accreditation standards
- **Drafting & structuring:** first drafts of emails, summaries, tables, briefing materials
- **Pattern identification:** highlights themes in qualitative data
- **Consistency & standardization:** applies shared language across reports and communications
- **Targeted analysis:** supports opportunity-faculty matching and tailored outreach
- **Early-stage sensemaking:** helps frame questions and surface options quickly

## Where human judgment is required
To provide trust, context, and accountability.

- **Final interpretation & decisions:** strategic choices, prioritization, and trade-offs
- **Policy, eligibility & compliance:** grant rules, accreditation standards, legal/financial risk
- **Equity & ethical considerations:** assessing impact on underrepresented or vulnerable groups
- **Context & institutional knowledge:** culture, history, politics, and informal constraints
- **Relationship-based work:** faculty engagement, leadership communication, trust-building
- **Accountability & defensibility:** owning outcomes in audits, reviews, and public settings

## How SIGNAL enforces them

| Boundary | Where it shows up in SIGNAL |
|---|---|
| Rapid synthesis (AI) | NOFO to Fact Sheet extraction *(planned, not built)* |
| Drafting & structuring (AI) | Draft alert and match table, always marked DRAFT (built); PI digest *(planned, not built)* |
| Targeted analysis (AI) | Opportunity screening for one researcher, project or topic with quoted evidence (built); two-way opportunity/faculty screening *(planned, not built)* |
| Final interpretation & decisions (human) | Rating is a screening result; RD confirms every High and Medium |
| Policy, eligibility & compliance (human) | Eligibility is never assumed; without a supporting quote it is "Needs verification". Fit and eligibility are separate: a High fit does not depend on eligibility, and a person confirms eligibility on the sponsor page |
| Equity & ethical considerations (human) | RD reviews the outreach list for who is surfaced and who is missed before any alert; Low and unverified profiles are not silently dropped from RD's view |
| Context & institutional knowledge (human) | Limited-submission status, internal deadlines, politics: entered by RD, never inferred |
| Relationship-based work (human) | Nothing is sent by the system; RD edits and sends every message |
| Accountability & defensibility (human) | Every claim carries a quote, citation and retrieval date; the decision log records who confirmed what |

## Hard rules
1. SIGNAL never sends, submits, or commits anyone to anything.
2. SIGNAL never invents a deadline, eligibility rule, award amount, or faculty interest. Missing stays "Not stated."
3. A person owns every outward-facing message and every rating used for outreach.
4. No Restricted data (SMU Policy 8.6) is entered.

## Learning Mode (planned, not built)
Applies only if and when Learning Mode is built (`docs/PRD_v0.2.md` section 14.1, `docs/LEARNING_MODE.md`). The boundaries above still govern it.

**May:** record feedback on a result; let the RD or an admin turn feedback into a verified correction (a rubric factor, an allowed value and a quote from the public text); use approved corrections to adjust retrieval ranking, to give the model a few labelled verified examples, and to propose worked examples for the rubric tests; measure results against a held-out set of verified cases; show which learning version produced a result.

**May not:**
1. Change a tier, a date, an eligibility status or a rule by itself. Tiers come from the rubric in code; a rubric change is a versioned change a person publishes.
2. Act on anything a user typed until a person has verified and approved it. User text never reaches a model prompt, a retrieval term list or a rubric.
3. Hide a Low or unverified opportunity from the RD's view. Down-weighting changes order, not visibility.
4. Turn one institution's correction into an assumption about eligibility, limited-submission status or internal deadlines for anyone else; those stay entered by the RD, never inferred.
5. Send, submit or commit anyone to anything.
6. Accept Restricted data (SMU Policy 8.6) or personal data in feedback.
7. Say or imply that SIGNAL "learns", "improves with use" or "is accurate" without a dated evaluation result with its number of cases.

