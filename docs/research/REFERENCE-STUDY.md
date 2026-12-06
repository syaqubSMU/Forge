# 21. Reference study: Ramp, Linear, Attio, Elicit, and what SIGNAL adapts

> Copy of `~/Documents/FORGE SIGNAL audit/docs/21-reference-study.md` (6 Dec 2026). Applied as D-24; see `DESIGN.md`. Screenshot paths refer to the audit folder.

6 December 2026. Owner request: "review my refs, identify why they stand out and why they work, review the internet … and adapt". Colour scope (owner answer): **refine within the brand**. The logo, brand navy `#244B70`, coral (evidence only) and the semantic colours stay. Neutrals, tints, surfaces, lines and how much each colour is used may change; every new step is listed below.

Method:
- **Measured:** each public homepage, measured in a headless browser at 1440 × 900, light scheme. The script computed background area, text colours, borders, fonts, sizes, radii and shadows (`scratchpad/refs/measure.js`; screenshots `refs/*-1440.png`, `refs/sheet.png`).
- **Read:** what the companies say about their own design, design press, review sites, and community threads.
- **Opinion** is marked as opinion.
- **Not studied:**
  - Anthony Hobday's Linear critique (404).
  - Frontend Masters "The Linear Look" (redirect chain not followed).
  - The Bootcamp/Medium "Rise of Linear style" article (403).
  - Reddit: searches found no Reddit thread specifically on these four. The community evidence is Hacker News, Product Hunt, G2 and TechRadar.

## 1. What each reference does (measured)

| | Ramp | Linear | Attio | Elicit |
|---|---|---|---|---|
| Canvas | White, with one warm off-white band (`#F4F2EF`) and a faint dot grid | Near-black `#08090A` / `#0F1011`; panels differ by 1–2 % lightness | White; panel steps at L\* 98.3 and 96.2 | Warm off-white `#FCFCF8`; one pale tinted band |
| Text colours | **Two:** ink at 100 % and the same ink at 60 % | **Three greys** (`#F7F8F8`, `#8A8F98`, `#62666D`) | Ink plus 3–4 greys, **all tinted toward blue** (Lab b\* −1.5 to −9.5) | **One hue:** dark teal `#083D44` at 100 % and 75 %. The brand colour *is* the text colour |
| Accent | Yellow, on the primary button and one ticker only | Almost none in chrome; colour lives inside the product shot | Black primary button; no brand colour in chrome | Teal fill on the one primary button |
| Lines | 1 px at about 10 % ink | 1 px at 8 % white | **1 px at 5–6 % black**; structure from soft layered shadows | **No borders at all** |
| Elevation | None (0 shadows) | Inset ring shadows | Layered: a 1 px ring plus a soft long shadow | One tiny inset shadow |
| Type | One family (Lausanne 400); h1 64 px regular | One family (Inter Variable). Body 400; **UI 510**; h1 64/64, −0.022 em | Inter **500 as the default UI weight**; Inter Display 600 h1 | Serif display (Plantijn 400) + grotesque UI |
| UI text sizes | 14 px dominant | 12–13 px dominant | 14 px dominant | 16–18 px |
| Hero | Product shown as monochrome line drawings + a live ticker of real counts | Product window in the hero | Product window, framed, under the headline | Product prompt card on a tinted field |

## 2. Why they work (sources)

1. **One neutral hue, colour withheld from the chrome.** Linear rebuilt its themes in LCH so lightness reads evenly across hues. It cut each theme from 98 variables to three (base, accent, contrast) and "limited" the blue in chrome for a more neutral, timeless look ([Linear, How we redesigned the Linear UI](https://linear.app/now/how-we-redesigned-the-linear-ui)). Its 2026 refresh moved further toward less saturated greys ([Linear, Behind the latest design refresh](https://linear.app/now/behind-the-latest-design-refresh)). Measured: Attio tints every grey toward one cool hue, and Elicit uses its brand hue as the text colour.
2. **"Structure should be felt not seen."** Linear's 2026 principle: fewer separators, softer contrast. It also dimmed the sidebar "a few notches" so content leads ("Don't compete for attention you haven't earned") ([Linear, 2026 refresh](https://linear.app/now/behind-the-latest-design-refresh)). Measured: Attio's lines are 5–6 % black, and Elicit has none.
3. **Show the product, not a promise.** All four put real product UI (or a faithful drawing of it) in the first screen. Ramp's agency built a "Bento box" product-graphic system to "bridge the gap" between brand and product ([Bakken & Bæck, Ramp](https://bakkenbaeck.com/case/ramp)). Attio's homepage embeds working tables and pipelines; reviewers single out record views as "uncluttered" ([TechRadar, Attio review](https://www.techradar.com/pro/software-services/attio-crm-review)).
4. **Restraint with one accent.** Ramp keeps its yellow to the main action. One designer credits Ramp with keeping its few strong assets and alternating "loud and quiet moments" (opinion, [LinkedIn post](https://pt.linkedin.com/in/henriquemeyrelles)).
5. **Medium weights, tight display tracking, small UI sizes.** Linear uses Inter Display for headings and Inter for body ([Linear UI redesign](https://linear.app/now/how-we-redesigned-the-linear-ui)). Measured: UI labels at 500–510, and display tracking −0.02 to −0.022 em.
6. **Evidence visible at the point of the claim (Elicit).** Sentence-level citations on every AI claim. Each table cell opens the supporting quotes in context, and low-confidence answers are "subtly flagged" ([Elicit](https://elicit.com/); [Elicit, Living documents](https://elicit.com/blog/living-documents-ai-ux)).
7. **Polish is mostly invisible craft and speed.** Linear says quality is the bugs users never hit ([Linear, Why is quality so rare](https://linear.app/blog/why-is-quality-so-rare)). Its speed is credited to local-first data (opinion, [DEV Community](https://dev.to/0xgosu/why-linear-feels-fast-local-data-small-updates-and-product-discipline-1m53)).

**Criticism to heed:**
- **Sameness.** "Almost every SaaS website looks the same" ([LogRocket](https://blog.logrocket.com/ux-design/linear-design)). The "Linear effect" is dark backgrounds, blurred gradients and glowing artefacts, and it makes sites hard to tell apart (opinion, [Rectangle, The Linear effect](https://rectangle.substack.com/p/the-linear-effect)). One Ask HN thread asks why every B2B SaaS looks like Linear/Stripe; a commenter notes it is the default output of AI site builders ([Ask HN mirror](https://hn.svelte.dev/item/46179202)).
- **What this means for SIGNAL:** adopt the *principles* (restraint, felt structure, product-first, evidence at the claim), never the dark-gradient look.
- **Elicit also shows what not to do.** It publishes user counts that disagree with each other ("over 7 million" vs "over 5 million") and accuracy figures from its own evaluation ([Elicit](https://elicit.com/)). SIGNAL's "never fake" list already rules both out.

## 3. Ranked principles and fit with SIGNAL

| # | Principle | Refs | Fits SIGNAL's trust register? | SIGNAL today |
|---|---|---|---|---|
| P1 | Show the real product in the first screen | 4/4 | Yes, with the recorded run only (real data, labelled) | **Gap.** The Home hero is text only; the real specimen sits two sections down |
| P2 | Structure felt, not seen: fewer and lighter lines, depth from small surface steps | 3/4 | Yes | Partly. Lines are 1.30:1 on white, the hero has a bottom rule, the specimen a 2 px ink top rule plus two hairlines |
| P3 | One neutral hue; colour withheld from chrome | 4/4 | Yes | **Already met.** Every neutral sits at hue 209–211°, the brand hue; navy appears only on actions; coral is evidence only |
| P4 | Two or three text levels, not four | 3/4 | Yes | Four levels (`--ink` 15.9:1, `--text` 11.6, `--text-2` 6.3, `--text-3` 4.8). `--text-3` reads as a fourth near-duplicate grey |
| P5 | Medium (500) weight for UI labels; regular body | 3/4 | Yes | Mixed. Row titles 500; header nav 500; table header and meta 400–600 |
| P6 | Evidence at the point of the claim | Elicit | Core to SIGNAL | **Already met** (quote with coral rule, retrieved date, sponsor link) |
| P7 | Live, real figures as proof | Ramp, Elicit | Yes, recorded counts only | **Already met** (funnel from `recorded-run.js`) |
| P8 | Warm neutrals | Linear 2026, Elicit, Ramp band | Owner choice (below) | Cool |
| ✕ | Dark mode, gradients, glow, logos, user counts, accuracy % | — | **No** | Not used; stays so |

## 4. Audit (screenshots `loop/two-shells/1440/`)

| ID | Rank | Finding | Evidence | Principle |
|---|---|---|---|---|
| A-1 | P1 | The Home first screen shows a headline, a paragraph and empty space; the product's best proof (a real rating and its quoted sentence) is below the funnel | `home.png` | P1 |
| A-2 | P2 | Rules compete with content: the hero's bottom border, the specimen's 2 px ink top rule plus label hairline plus bottom hairline, and section bands on Home | `home.png` | P2 |
| A-3 | P2 | Four text greys. `--text-3` (4.8:1) and `--text-2` (6.3:1) are hard to tell apart and both carry metadata | token table | P4 |
| A-4 | P3 | The Results header has 4 lines of grey metadata before the funnel. It is required provenance (D-20, T-2), but it is set as one undifferentiated block | `results-recorded.png` | P2, P4 |
| A-5 | P3 | Elevation: one shadow token (`--shadow-pop`, menus only). A product surface on Home has no way to sit forward except borders | `app.css` | P2 |

## 5. Proposal for approval (no code yet)

Each item is approved, adjusted or rejected separately. **Token changes** (contrast against white):

| Token | Now | Proposed | Why |
|---|---|---|---|
| `--line` (structural dividers) | `#DDE2E7` (1.30:1) | `#E5E9ED` (1.22:1) | P2. Dividers are not controls, so 3:1 does not apply. `--line-2`, `--line-3` and `--border-control` (3.21:1 on control edges) stay unchanged |
| `--text-3` | `#68737D` (4.84:1) | retired as a separate grey: alias to `--text-2` `#56616D` (6.31:1) | P4. Three text levels: ink, body, secondary. Contrast only goes up |
| **new** `--shadow-frame` | — | `0 0 0 1px rgba(24,35,45,.06), 0 1px 2px rgba(24,35,45,.04), 0 16px 40px -16px rgba(24,35,45,.14)` (ink-derived) | P2/A-5. Lets one product surface sit forward without a border. Used only for the Home product frame |

No other colour value changes.

**Layout and usage:**
1. **A-1, product-first hero.**
   - At ≥1024 px the hero becomes two columns: headline, lead and actions on the left; the real recorded specimen on the right, in a white frame with `--shadow-frame`. The specimen shows the fit word, the title and the quote with its coral rule and retrieved date, labelled "Recorded example".
   - Below 1024 px the specimen follows the actions.
   - The separate "Every rating shows the sentence it rests on" section moves up into the hero; its heading becomes the frame's caption.
   - Same `#homecard` element and `homeSpecimen()`; no new data.
2. **A-2, fewer rules.**
   - Drop the hero's bottom border; the funnel band's canvas tone separates it.
   - The specimen loses its 2 px ink top rule and outer hairlines inside the frame.
3. **A-4, Results metadata hierarchy.** It stays visible, per D-20/T-2: researcher and areas in body size, provenance in one secondary paragraph. Not shortened or hidden, since that is your trust decision.
4. **P5:** table headers and label text at Inter 500; body stays 400.

**Owner question, warm vs cool neutrals.** Linear's 2026 refresh and Elicit use warm greys. **Recommendation: keep cool.**
- SIGNAL's neutrals share the navy's hue, which is what makes the palette read as one system (P3).
- A warm off-white beside navy would split the palette.
- Warm cream is also one of the most common generated-design defaults, so it would work against looking distinct.
