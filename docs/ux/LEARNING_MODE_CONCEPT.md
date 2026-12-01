# Learning mode: concept (design only, not built)

Status: proposal for the project manager, the architect and the owner. Nothing here is built or merged. I have not seen the course rubric itself (the owner has it); the alignment note uses the project manager's summary.

## What the owner asked for
People give feedback and verified corrections on results, and the system improves from them.

## The idea in one paragraph
A person can say, on any result card, whether the result looks right, or what is wrong with it, with a short reason. The feedback goes into a queue. An administrator reviews each item and approves or rejects it. Nothing in SIGNAL changes until a person approves, and even then the live rating logic does not change by itself: approved corrections become **verified examples** that the team uses to measure and, through a reviewed and versioned change, to improve the rubric and prompts. The page never says SIGNAL "learns" instantly.

## 1. Where a person gives feedback

**On a result card (Results page).** One quiet text button at the end of each card, after the Evidence panel: **Give feedback on this result**. It is closed by default, so the 90-second demo path (describe the researcher, run, open a result, open the calendar) shows nothing extra except one small line per card. It opens a panel under the card (a real toggle, `aria-expanded` changes).

```
 [ card: title, badges, rationale, Your check, Evidence v ]
 Give feedback on this result  v
 +--------------------------------------------------------------+
 | What would you tell us about this result?                    |
 |  ( ) Looks right                                             |
 |  ( ) The rating seems wrong                                  |
 |  ( ) A quote does not support the claim                      |
 |  ( ) Eligibility or a date is wrong                          |
 |  ( ) Something else                                          |
 |                                                              |
 |  [ shown after the choice: see below ]                       |
 |  Why? (one or two sentences, up to 280 characters)           |
 |  [____________________________________________] 0 / 280     |
 |  ! Use public information only. Do not type names of real    |
 |    people, student records, health or financial details.     |
 |  [ Send feedback ]   [ Cancel ]                              |
 +--------------------------------------------------------------+
```

Follow-up fields by choice (all optional except the reason, and the reason is optional for "Looks right"):
- **Rating seems wrong:** the card lists the five factors the model gave, each with a select showing the model's value and the allowed alternatives (centrality, repositioning, can the researcher lead, career-stage exclusion, positioning rule broken). The person changes only the factor they disagree with. They do not pick a High, Medium or Low: the rating is calculated by code from the factors, so the correction is to a factor, which keeps the rule "the model proposes factors, code decides the rating".
- **A quote does not support the claim:** radio list of the quotes on that card (quote text, which claim it was used for); the person picks one.
- **Eligibility or a date is wrong:** a short select (eligibility, sponsor deadline, other date) and the reason; a link to the sponsor page is already on the card.

**General feedback (footer).** The proposed "Tell us what was hard" link (item B4) opens the same panel component with a different first question ("What was hard or confusing?" and which page). One component, one queue, with a field `kind`: `usability` or `result`.

**Recorded example.** Feedback on the recorded cards is allowed when the pages are served by an engine, and is labelled "feedback on the recorded example". On the static public site (no backend) the per-card button is hidden and only the footer link is shown (its destination is the owner's decision).

## 2. What the person is told
After sending, the panel is replaced by a short confirmation (focus moves to its heading, announced politely):

> **Thank you.** A person reads feedback like this. Nothing in SIGNAL changes until a reviewer approves it, and your feedback does not change this result.

Nothing promises improvement, speed or accuracy. The panel also says what is stored: "Your words, the result they refer to, and the time. No name or email." Retention follows the run log (90 days) unless the owner decides otherwise.

## 3. How an administrator reviews
A **Feedback** section in Settings (admin only, behind the existing admin sign-in). It is a table, newest first, with filters (status, kind, result):

```
 Status  Kind     Result (title, number)           Type             Proposed change          Age
 New     result   PAR-25-079 ...                   Rating wrong     centrality: central ->   2 h
                                                                     adjacent
 [ open an item ]
 +--------------------------------------------------------------------+
 | The card as it was shown (title, number, rating, factors, quotes,   |
 | source link) | What the person said | Reason (text only)            |
 | Reviewer note [______]                                              |
 | [ Approve as verified correction ] [ Reject ] [ Needs more info ]   |
 +--------------------------------------------------------------------+
```
- Approve, reject and needs-more-info are the only actions. Each records who, when and why in the audit log.
- Rejection needs a one-line reason (kept for the team, not shown to the sender).
- An approved item becomes a **verified example**: a record of (opportunity text as retrieved, researcher profile as sent, model output, corrected factor or quote verdict, reviewer, date). Verified examples are listed with a CSV export for the evaluation set.
- Nothing is applied to the live engine automatically. Using verified examples to change the rubric or prompts is a separate, reviewed change with a new rubric version, announced on the page where the rubric version is shown.

## 4. Safety and data
- Free text can contain personal data. The page warns, the server should refuse obvious patterns (email addresses, long digit strings, URLs other than grants.gov) and the admin sees text only (rendered as text, never as HTML).
- Rate limit per visitor address; a tester's access-code label (not a name) is stored with the item when a code was used.
- This is new data collection from testers. Before testers use it the owner should check data protection (the OIT self-review) and whether the class instructor or Research Integrity and Compliance considers tester feedback to need any review.
- Feedback is open to the public in the open demo window only if the owner chooses; the safer pilot choice is codes only, with the footer usability link open to everyone.

## 5. Accessibility (WCAG 2.1 AA)
Disclosure button with `aria-expanded`; fieldset and legend around the radio group; every field labelled; the 280 limit shown as text ("0 of 280") with a polite live region that updates after typing pauses, not on every key; errors linked with `aria-describedby`; Escape closes the panel and returns focus to the button; confirmation heading takes focus; works at 320 px and 1280 px; no time limit; colour never the only signal; keyboard order follows the visual order. I would test with axe, a keyboard walk and, with a person, a screen reader (not done so far for any page).

## 6. First-time grader and the demo path
Closed by default, no pop-up, no banner, no required step. One small text line per card. The label bar, the cards and the calendar are unchanged. A grader who never opens it loses nothing; one who does can finish in about 20 seconds. I would not add anything to Home or Find funding.

## 7. Suggested order (smallest useful first)
1. Footer "Tell us what was hard" (usability) plus per-card "Looks right / Something is wrong" with a reason, stored only. No admin screen: the engineer's admin API lists items.
2. Quote and factor correction fields.
3. Admin review screen and verified-example export.
4. Evaluation run on the verified examples and a reviewed rubric change (architect's call).
Given the live demo is worth the most marks and the link must work for graders, I would build step 1 only before grading, and only if it adds no risk to the demo path. Steps 2 to 4 after.

## Alignment note
- **Rubric.** Pilot-ready item 3 (stable enough for a small test group to give iterative feedback) is directly served by step 1. Item 2 (outputs grounded) is served by the "quote does not support" path. Report criterion "functionality: stakeholder-ready UI" is helped if feedback is easy and invisible until wanted; hurt if it adds friction, so it stays collapsed.
- **Owner decisions followed:** learning mode as asked; AI proposes and a person decides (approval gate); no personal or restricted data (warning and refusal patterns); plain words.
- **Documents.** SIGNAL_BOUNDARIES and the PRD, as far as I have read them, do not describe feedback collection, verified examples or any use of tester text. The PRD and ARCHITECTURE would need a new section (data stored, retention, who can see it, admin role) before this is built. The "system improves" wording must not appear on the pages or in the slides until there is evidence; say "feedback is reviewed by a person" instead.
- **Deviations.** None built. Possible conflict: the open demo window has no accounts; feedback then has no author, so spam and personal data are the main risks (rate limit and refusal patterns).
- **Owner is asked to approve, in plain words:** "A small feedback button on each result, closed unless someone opens it; feedback reviewed by an administrator before anything changes; approved corrections kept as verified examples for testing and for reviewed improvements, never changing live results automatically. Build only the first step before grading."
