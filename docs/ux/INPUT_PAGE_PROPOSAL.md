# Find funding (input page): six small changes before the freeze (proposal only, nothing built)

Status: proposal for the project manager, the architect and the owner, 5 Dec 2026. Excluded as asked: merging Home and Find, a single box, tabs. Measured on the current latest branch (bd8ecc3) with the fake zero-cost engine; nothing was run on the hosted engine except read-only requests.

## What I measured
- The example button ("Use the example researcher") is already in latest.
- At 1366x768, 1024x768 and 1920x1080 the example button, the research-areas box and the Find button are on one screen. At a 125 percent browser zoom on a 1366x768 screen (effective 1093x614) the Find button still fits but the bottom of the research-areas box does not (it ends at 732 px). That does not matter for the demo because the example fills the box.
- `GET /api/health` exists, is read-only, spends nothing and takes no code.
- The page's waiting card shows an elapsed timer and a generic message; it has no way out if the search hangs, and nothing tells a visitor that the free host may be waking up.

## Ranked by value for the live walkthrough and the grader
| # | Change (in words) | Why it helps | Risk to tests and flows | Effort | Needs app.js |
|---|---|---|---|---|---|
| 1 | **Wake the engine as the page opens.** When Find funding opens on a live address, send one silent `GET /api/health` (no spend, no code). If the first search request is still waiting after 10 seconds, say plainly: "The service may be waking up after a quiet period. This can take up to a minute the first time." | The biggest demo risk is a cold free host: the presenter clicks Find and nothing happens. Waking it while the form is being filled usually removes the wait, and the message explains it if it does not. | Low. One new read-only GET, live pages only (never in the recorded view, so the "no /api/ calls" test stays true). New tests: slow health, slow run, health failing (silent). Ids and access states unchanged. | 2 h | Yes |
| 2 | **A safety net in the waiting card.** Keep the timer; add honest time-aware lines with no speed figure: from 20 s "Still working. A search can take a minute or more, and longer when several people search at once."; from 60 s "Still working. You can keep waiting, or look at the recorded example." and a **See the recorded example** button appears inside the card (and Stop waiting stays). | Rubric: the link must work and the presenter cannot switch computers. If the engine stalls, the presenter has an on-page exit that still shows a real result. | Low to medium. Touches the waiting card tests (timer text, stop button); recorded switch already exists. | 1.5 h | Yes |
| 3 | **After "Use the example researcher", move focus to the Find button** and say so in the status line ("Example filled in ... Press Enter to find opportunities."); add one line under the button: "You will get rated opportunities, each with the sentence behind its rating, a deadline calendar and a draft alert to review." | A one-key demo path (example, Enter) and a clear next step; sets expectations for a first-time viewer. | Low. Focus tests for the example button change (focus now on Find); the status text test changes. | 1 h | Yes (a few lines) plus match.html text |
| 4 | **Research areas box: a placeholder and plainer help.** Placeholder (grey, fictional): "Cancer early detection and biomarkers" on its own line; help line: "One research area per line, in the researcher's own words." | The box starts empty in live mode with only a small hint; a first-time viewer sees the format immediately. | Very low. HTML only; the box is cleared by script as before. Check axe contrast. | 0.5 h | No |
| 5 | **Name field wording.** "Name (required)" becomes "Researcher's name" with the line "A label for this search and the draft alert." | A grader may wonder why a name is asked. | Very low; the validation message and ids stay. | 0.25 h | No |
| 6 | **When a search finishes, focus the "See the results" link** (the status still says how many opportunities were rated). | The demo continues with one Enter: no hunting for the next step. | Low. The "done" panel focus test changes. | 0.5 h | Yes (a few lines) |

Total about 6 hours with tests; all six fit before a freeze on the evening of 6 Dec if started now. Order of work follows the table; items 4 and 5 can ship alone if time is short.

## Considered and not proposed
- The wording of the daily-cap and access-code messages: the text comes from the engine and is already plain; the page puts the recorded example first. A wording change belongs to the engineer.
- Making the page fit at 125 percent zoom: the Find button already fits and the example fills the box; the rehearsal on 7 Dec should use the classroom's real resolution and zoom.
- The four-way "What are you starting from?" choice: structural, after grading.

## Alignment note
- Rubric: intuitive UI, smooth live demo, link works (items 1, 2, 3, 6); clarity for a first-time viewer (4, 5).
- Documents and decisions: no new claims about speed or accuracy (the architect removed speed figures); DR-8 recorded view unchanged; DR-9 access states unchanged; no new data collected; the only new request is a read-only health check to our own origin; no inline script or style (CSP rule).
- Tests I would rerun for each: required, open, example and fold, recorded-pages, live-deploy, footer, CSP scan, axe at 320, 1280 and 1920.
- Owner ask in plain words: "Approve six small changes to the Find funding page so the live demo is smoother: wake the service while the form is filled, give a recorded-example exit if a search stalls, make the example path one keypress, and clearer labels. All before the freeze on 6 December."

## Status after build (5 Dec 2026)
Built on branch `feat/ux-input-page`, one commit per item, plus one follow-up commit for the architect's conditions. Notes the architect asked to record:
- **Waking up.** The "may be waking up" message is keyed to the health check made when the page opens, not to the search: it shows only if that check is unanswered after 8 seconds (the project manager accepted 8 seconds), and the same sentence appears in the waiting card only while that health check is still unanswered. A normal search takes about 20 to 30 seconds (about 40 seconds round trip), so nothing is ever keyed to how long the search takes. A failing health check stays silent.
- **When the Render engine serves the pages, loading the page already wakes it** (the first request to the host starts it). The health ping adds value for a tab that was left open past the host's idle time.
- **Leaving does not cancel a search.** The 60-second text says so; the search may still finish and count against today's limit.
- **Expectation line (exact):** "Results show each rated opportunity with the sentence behind its rating, a deadline calendar and a draft alert for you to review. Some searches find none."
- **Tests:** a real second search with the same access code while the first is in flight is refused with the engine's message word for word, and a retry after the first finishes works and leaves the right number of runs.
