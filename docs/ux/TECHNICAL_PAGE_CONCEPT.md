# Technical documentation for reviewers: page concept (design only, not built)

Status: proposal for the project manager, the architect and the owner. Build only after the content (docs/TECHNICAL_DOCUMENTATION.md, written by the architect with the engineer's facts and a plain-language pass by the Web Content Editor) is approved. Nothing here is built or merged.

## Who it is for and what it must do
The typical reader is OIT or another evaluator who will check what the system does with data, which model and prompts it uses, what limits and controls exist, and what was and was not tested. They may read for ten minutes or for an hour, jump around, copy the prompt text, and print the page or save it as a PDF. The page is public, static and needs nothing from the engine.

## 1. Page shape
```
 [recorded label bar when shown]                      (unchanged, every page)
 FORGE SIGNAL   Home  Find funding  About  (gear)
 -----------------------------------------------------------------------
  TECHNICAL DOCUMENTATION FOR REVIEWERS
  How FORGE SIGNAL works, what it does with data, and how it was checked
  Version [x] · last updated [date] · for reviewers      [ Print this page ]

  Start here
  +------------------------------+  +--------------------------------+
  | 10-minute read               |  | One-hour read                  |
  | 1 What it is and is not      |  | Everything, in this order:      |
  | 2 How a search works         |  | 1 to 10 (links)                 |
  | 3 Data and privacy           |  | plus the PRD and ARCHITECTURE   |
  | 4 Limits and controls        |  |                                |
  | 5 What was and was not tested|  |                                |
  +------------------------------+  +--------------------------------+

  [ On this page ]   | 1 What it is and is not
   1 What it is ...  |    short text
   2 How a search..  | 2 How a search works   (step diagram + text list)
   ...               | 3 Where data goes      (data-flow diagram + table)
   (sticky left,     | 4 The model, the prompt and the schema (code blocks)
   wide screens;     | 5 Controls and limits  (tables)
   a closed list on  | 6 Data and privacy
   phones)           | 7 Security
                     | 8 Testing and evidence
                     | 9 Accessibility
                     | 10 Running it (hosting, budget, access codes)
                     | 11 Known limits
                     | 12 Source documents (links)
```
One column on phones; the contents list becomes a closed "On this page" disclosure at the top. One `h1`, then `h2` per section, no skipped levels. The same footer (disclaimer, copyright line) as every page.

## 2. Diagrams, always with a text equivalent
- **How a search works:** the About page's step flow, reused: an ordered list of boxes in a fixed order (Read stored Grants.gov records, filter to the deadline window in code, rank by shared words in code, the model reads each candidate and reports observations with quotes, code checks every quote, a published rubric computes the rating, code computes the dates, a person reviews and decides). Each box says who acts (model, code, person) in words as well as in style (outlined, filled, solid), so colour is never the only signal. It is a real ordered list, so the text equivalent is the diagram.
- **Where data goes (data flow):** a simple inline SVG with `title` and `desc`: browser, hosted engine, database, Grants.gov, model provider, with arrows labelled by what travels. Directly under it, a table with the same content: From, To, What is sent, Why, Stored or not. The table is the accessible version and is what OIT will read.
- Nothing is an image-only diagram; no third-party image or script.

## 3. Prompt and schema blocks
Each block sits in a two-column pair on wide screens (code left, "In plain words" right) and stacks on phones:
```
 System prompt                              In plain words
 +--------------------------------+  The model is told to use only the
 | You judge whether a researcher |  sources it is given, copy quotes
 | fits a funding opportunity...  |  exactly, say "Needs verification"
 +--------------------------------+  when eligibility is not stated, and
 [ Copy ]  (status: "Copied")          never use percentages.
```
- Monospace, no syntax colours needed, long lines scroll inside the block (`tabindex="0"`, labelled region) and wrap in print.
- **Copy** is a real button; its result is spoken through a polite live region ("Copied" or "Copy did not work: select the text and copy it"); it falls back to selecting the text if the clipboard is refused.
- The blocks are static text. To stop them drifting from the code, I suggest a small test that compares each block with its source in the repository (the prompt constant and the schema), run when the page changes. That test needs the repository, not the engine.

## 4. Tables
Controls and limits (daily caps, per-visitor limits, access codes, budget stop, body size, retention) are tables with a caption, column headers and short cells. On phones each row becomes a stacked card using the table pattern the Calendar already uses (`data-label`), so nothing scrolls sideways. Numbers come from the architect's content, not from the engine at run time.

## 5. Links
- PRD and ARCHITECTURE: links to the public repository on the `latest/main-2026-11-29` branch, for example `https://github.com/syaqubSMU/Forge/blob/latest/main-2026-11-29/docs/ARCHITECTURE.md`, with a visible note "opens in a new tab" in the link's accessible name. These are outbound links only; the page loads nothing from GitHub.
- Where the page is linked from: the footer of every page and from About, both with the link label "For reviewers" (owner decision, 5 Dec; the page heading is "Technical documentation for reviewers" and the file is technical.html), added after the copyright-footer branch is merged, on top of it) and one sentence in About (the Web Content Editor's area). Not in the header menu, so the public path stays as simple as the owner wants.

## 6. Print and PDF
Print stylesheet: hide the header, step bar, contents sidebar and buttons; keep the label bar, the title, the version line and the footer; black text on white; 1.5 cm margins; headings stay with the text after them; tables and code blocks do not split across pages when short, wrap when long; external links print their address in brackets after the text so a paper copy is usable; no section is collapsed in print (so I will not hide core content behind `details`). A "Print this page" button calls the browser's print (works on the real site). Test: render the print view to a PDF and check page count, clipping and that every link address is visible.

## 7. Recorded view and no engine
The page is static and makes no `/api/` request. In the recorded view it shows the same label bar as every page. It needs nothing from the engine; the version and last-updated date are text in the page. (If the team later wants "model and rubric version in use", that would need `/api/health` or similar; I recommend not doing that now.)

## 8. Accessibility (WCAG 2.1 AA) and responsiveness
Landmarks (`main`, a labelled `nav` for the contents), skip link, one `h1`, ordered headings, tables with captions and `scope`, code regions that take focus and scroll, diagram text equivalents, contrast checked by axe, focus outlines, no animation, content reflows to one column at 320 px and at 400 percent zoom, works up to 1920 px with a readable line length (about 70 characters). Tests I would run: axe at 320, 1280 and 1920; a keyboard walk (skip link, contents, copy buttons, tables, links); no sideways scroll at 320; the print render; no third-party requests; no `/api/` requests in the recorded view; the copy button with the clipboard refused. Not testable by me: a screen reader and a first-time evaluator.

## 9. Build plan
1. When the content is approved: one static `technical.html` in the same visual style, plus a small block of CSS and a few lines of JS for the copy buttons.
2. A check that each section heading in `docs/TECHNICAL_DOCUMENTATION.md` appears in the page, and that code blocks equal their sources.
3. After the copyright-footer branch is merged: the footer link on every page, as one small commit on top.
4. Add the page to my recorded-pages and axe suites.

## Alignment note
- **Rubric:** supports "clarity and technical implementation" (10 points) and the grading team's need to test and understand the product; does not touch the 90-second path (footer link only).
- **Owner decisions followed:** a public technical page for OIT, a short start-here with two reading paths, a printable layout, no third-party requests, a simple menu.
- **Documents:** consistent with SIGNAL_BOUNDARIES and DR-8 (label unchanged); the page must not claim anything the architect's document does not state (no accuracy, speed or cost figures beyond what the architect supplies and verifies).
- **Risks:** the page is long, so it is never in the header and the footer link is plain; copying prompts is safe only if they contain no secrets (the architect should confirm before publishing); static copies of prompts and limits can go stale, hence the check in the build plan.
- **Needs from the engine:** nothing.
- **Owner ask in plain words:** "Approve a plain, printable technical page for reviewers, linked from the footer and from About. It starts with a ten-minute and a one-hour reading path, shows how a search works as a step list, shows what data goes where in a table, and lets reviewers copy the model's instructions. I will build it once the content is approved."
