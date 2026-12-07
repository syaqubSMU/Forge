# Phase 3: journey verification and refinement

Branch `ux/phase2-architecture`, local only. Fixes are in commit `e610f7c`. Tests: 346 passed, 5 skipped.

## How it was run
- **Live journeys (C1, C2, C4)** ran against a local fake server on port 8770. It uses a mock model and injected source listers, so there were no API calls and no cost.
- **Example and demo journeys (C3)** ran against the static demo copy on port 8765.
- **Widths:** 390 (phone), 1024 and 1440.
- **Comparison:** each screen was checked against the frames in `docs/ia/wireframes.html`.
- **What was not touched:** production, Render, GitHub Pages and the isolated preview.

## Journeys
| Journey | Result | Checked |
|---|---|---|
| C1 Faculty researcher (phone, live) | Pass | Home matches H-m. A card opens Step 2 with the type set. An empty Continue shows inline errors and a count, and moves focus to the first field. The scope sentence appears only in Step 3. The Finished panel focuses "See results" and shows the Run ID. The detail is a full-screen dialog with Back, Previous and Next. Deadlines offers downloads, and its titles open the result in Results. |
| C2 Research administrator (1440, live) | Pass | "Start new search" asks before replacing. Ran a project search with 6 months, 30 days lead time and "Medium and above". Editing from Step 4 returns to Review. j and Enter open the detail. The Alert draft validates email inline, can be confirmed by keyboard alone, and focuses the confirmation. Edit search returns to Step 4 with entries kept. |
| C3 First-time evaluator (1024, example) | Pass | The example matches X1: inputs panel, Set aside (8) with rules, and the detail. Deadlines explains why no files are offered, and Alert draft lists the ways to share. "Start your own search" opens the visitor's own draft at Step 2, untouched. The example never wrote to tab storage. How it works links to Technical documentation. |
| C4 Returning user (1024, live) | Pass | With a finished search in the tab, the header shows Results and it reopens that search. With a draft mid-search, Find funding resumes at the step reached with entries kept. With the tab closed (storage cleared), Results, Deadlines and Alert draft each show "No search in this tab" with Find funding and Explore an example. |

## Findings and fixes (commit `e610f7c`)
1. **"Explore an example" offer was a button that stored state.** It is now a plain link to `results.html?example=recorded` (glossary F19, decision F1).
2. **Real live searches would have printed "undefined" as their source.** A live source object has no `system` field, and the fake server never exercises that shape, so local testing missed it. The note now names the three sources and says when the Texas web search did not complete. Checked by putting a live-shaped source into a stored run.
3. **The alert draft always said "your research areas".** It now says "your project description" for project searches and "these topics" for topic searches.
4. **Phone agenda rows on Deadlines were indented.** The boxed-table first-cell inset outranked the stacked layout. Fixed with a more specific rule.
5. **Home had two filled "Find funding" buttons on one screen** (refinement pass 1). The wireframes draw the header button outlined (`.b.hp`) on every marketing frame. It is now outlined on Home, How it works, About and Technical documentation, so each page has one filled button.

Only one refinement pass was needed; the brief allows up to three.

## Not verified
- **VoiceOver and other screen readers.** Focus order, labels and dialog attributes were checked in the DOM only.
- **The reduced-motion system setting.**
- **A real live search.** The real source shape was checked with a stored run, not a paid search.
- **Real browsers other than the app's built-in pane** (Safari, Firefox, mobile devices).
- **The isolated preview.** Not updated; waiting for approval.
