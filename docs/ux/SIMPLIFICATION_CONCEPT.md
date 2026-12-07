# Simplest honest version of the 90-second path: concept (design only, not built)

Status: proposal for the project manager, the architect and the owner. Nothing here is built or merged. I know the Kindora demo only through the project manager's description (one input, one list of simple cards, one next action, no wizard); I have not opened it and I am not copying it. The rubric summary comes from the project manager; I have not seen the rubric itself.

## The path we are simplifying
Today a first-time grader meets: Home, then Find funding (a four-way "what are you starting from" choice, name, career stage, research areas, rules, options), then a four-step bar (Find funding, Results, Calendar, Review), seven pages in all. The live path to a result needs about eight actions. The simplest honest version keeps what makes SIGNAL different (quote evidence, "Needs verification", human review, no percentages, the recorded fallback, accessibility) and removes everything else from the first screen.

## 1. One front door: Find
The home page and Find funding become one page. Nothing is gated and there is no sign-up.

```
 FORGE SIGNAL            Find   Results   Review            (About in footer)
 --------------------------------------------------------------------------
  Find funding that fits a researcher
  Describe the researcher's work
  [ Photochemistry and flavin biology in plants.                      ]
  [ Light-driven protein dynamics.                                    ]
  Use the researcher's own words. One research area per line works best.

  [ Find opportunities ]   [ Use the example researcher ]
  I have an access code                       (open window: one line; required mode: the card)
  > More options  (name, career stage, rules, deadline window, internal deadline, funders, show results rated)

  What you get, in three lines + one real recorded result (below the fold)
```
- Safe defaults sit behind "More options": window 3 months, internal deadline 14 days, funders federal, show results rated All. Nothing has to be opened.
- "Use the example researcher" fills the fictional profile used in the recording, marked fictional. It also shortens the live demo.
- The four-way "starting from" choice goes. The engine still supports project text and keywords; the UI offers them later, under More options, only if the team wants them.
- Engine facts I checked on the integration engine with the fake model (no live call): the engine rejects an empty `input_text`, so a blank name cannot be sent as it is; a run with only `input_type: "project"` and the description as `input_text` works with an empty profile. So the box can be sent either as research areas (one per line, with a placeholder name such as "Researcher") or as a project description. Which one is the better fit with SIGNAL_BOUNDARIES ("checks only against the research areas a person confirms") is the architect's call; I lean to research areas.
- In the recorded view (no backend) the same page shows the read-only input that made the recording and one button, "See the recorded results".

## 2. One results page with a Calendar tab
```
 Results   [ Opportunities | Calendar ]            [ Draft an alert for review ] [ Download shortlist ]
 7 opportunities rated, from 15 checked (coverage line)         > Filter
 +---------------------------------------------------------------+
 | Academic-Industrial Partnerships (AIP) ... (R01)              |
 | National Institutes of Health · PAR-25-079                    |
 | High · Direct fit      Closes Jan 7, 2027 (43 days)           |
 | One plain sentence on why it fits.                            |
 | Eligibility needs verification: read the sponsor page.        |
 | Evidence (3 quotes) v   How this fit was calculated v         |
 +---------------------------------------------------------------+
```
- The card shows opportunity, sponsor, the High, Medium or Low word with its tier label, one plain sentence of why, the deadline and days left, and a quiet "Needs verification" line (text, not a coloured badge). The quote evidence is on request, as now.
- "One plain sentence" comes from the model's rationale. I would show its first sentence with a "More" link, not rewrite it; the eligibility caveat already appears in the "Your check" line. If the rationale is long, the architect should decide whether a short summary field is acceptable (it would be model-written text, so it needs the same quote rules).
- The Calendar becomes a second tab on the same page (tabs with real tab semantics, arrow keys, the selected tab named in the URL hash). It keeps the grouped tables, the "needs a decision" list and the downloads.
- The six filters collapse into one "Filter" disclosure, closed by default. With about seven cards nobody needs them first.

## 3. One next action
Primary: **Draft an alert for review** (goes to Review, where the confirmation tick and the human decision stay). Secondary: **Download shortlist** (.xlsx, live runs only; hidden in the recorded view, which has no files). The calendar file (.ics) stays inside the Calendar tab.

## 4. Navigation
Header: Find, Results, Review. About and the boundaries in the footer. The settings gear leaves the public header (the project manager's R8); an administrator reaches Settings by its address. The second-level step bar goes. "Review: you decide" keeps its name, because it carries the human-in-the-loop message.

## 5. What merges, what disappears, what it does to the rest
| Today | Becomes | Effect |
|---|---|---|
| index.html (Home) and match.html (Find funding) | one page (the front door); the other address redirects | Rewrites the first screen, the access card placement and the recorded-view input panel |
| Four-way starting choice, career stage, rules | behind More options | The live form ids stay, so the access and run code keeps working |
| calendar.html | tab on results.html; calendar.html redirects to results.html#calendar | Calendar tests, downloads and the label bar move into the tab |
| Four-step bar | removed | Header carries three items |
| settings.html | admin only, not in the public header | Recorded-view Settings note is no longer needed |
| about.html, review.html | unchanged (About moves to the footer) | Review tests unchanged |
- Tests: the recorded-pages suite goes from seven pages to five (Find, Results with its tab, Review, About, Settings for admin); the access-code and open-window suites keep their steps because the ids and the card position stay, but their selectors and screenshots need redoing; the 7-page axe run becomes five pages plus the tab state; the keyboard walk must cover the tabs.
- Recorded example: the label bar stays on every page and on both tabs (DR-8); the read-only input moves to the front door; deadlines still counted from the recording date.
- Access-code states: unchanged in logic (open window: one line; required mode: card above the box; the same states and messages). The card needs to sit above the single box.
- Documents: UX_IMPROVEMENT_PLAN, RECORDED_RUN_DESIGN and the access-card section need updating after the change, and the access screenshots re-made.

## 6. What could go before Dec 2, and what must wait
Smallest safe change (one branch, no id or flow changes, full suites rerun):
1. A "Use the example researcher" button on Find funding in live mode (fills the fictional profile, marked fictional).
2. Move Career stage and Positioning rules into the existing Options disclosure and tighten the top of the page so the research-areas box and the button share one screen at 1366x768 (CSS and small markup change).
3. The small fixes already listed for approval (punctuation next to "I have an access code", the duplicated recorded-example button).
Must wait until after Dec 2 and the grading window: merging Home and Find, the Calendar tab, the new navigation, the card summary line, the Filter disclosure, hiding Settings from the header, and any change to how the box is sent to the engine. They change the structure that the rubric-critical live path and all my tests depend on, and a bug here could cost the live demo.

## Alignment note
- **Rubric first:** the grader's route to a live result is shortest with one box, one example button and no wizard; this is the clearest functionality and stakeholder-readiness gain. Risk: a structural change right before the demo. Hence only item 6 before Dec 2.
- **Owner decisions followed:** simplicity at first sight (home page "simplicity, not clutter"), the human boundary visible, no percentages, the recorded fallback. The earlier decision "start with an empty live form" is reversed by the example button (the rubric wins).
- **Documents:** SIGNAL_BOUNDARIES (confirmed research areas, human decides), DR-8 and DR-9 (labels, access states) are kept. How the single box maps to the engine needs the architect, and navigation changes need the UX plan and PRD wording updated.
- **Not copied:** only the structure the owner liked (one input, one list, one action) is taken; the brand, evidence quotes, "Needs verification" and Review stay ours. No website reading, no sign-up gate, no invented figures.
- **Not tested:** nothing built; no user test; the Kindora demo not seen by me.
- **Owner ask in plain words:** "Approve a smaller first screen: one box to describe the researcher, an example button, everything else under More options. After grading, merge Home and Find, put the calendar on the results page as a tab, and cut the menu to Find, Results and Review. Before Dec 2, do only the example button, the tidier form and two small wording fixes."
