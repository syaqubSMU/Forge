> **Editor's note (6 Dec 2026).** The prompt below is kept verbatim. Where it names things that differ in this repository:
> - `CLAUDE-PROMPT.md` does not exist (§02 and §24 name it).
> - The PRD is at `docs/PRD_v0.2.md`.
> - `docs/user-flows.md`, `docs/edge-cases.md` and a top-level `screenshots/` folder do not exist. The user flow and edge-case matrix are in `docs/redesign/GUIDED-SEARCH.md` (§1 and §3), and the screenshots are in `docs/redesign/screenshots/loop/`.
> - "About" and "Methodology" are one page, `about.html`, since the owner's request of 6 Dec 2026.
> - §22's "Do not merge into main" was overridden by owner decision D-23 on 6 Dec 2026: the redesign was merged into `main` (PR #14).

What you need is a self-critique and iterative refinement loop that prevents Claude from treating the first working implementation as the finished design.
It should behave like a senior designer conducting multiple design reviews: implement, inspect, critique, prioritize, refine, test and repeat.
The most important requirement is that Claude evaluates actual browser screenshots and user interactions, not just its own source code.
The self-improvement loop
Master Claude Code prompt: Autonomous UI/UX refinement loop
FORGE SIGNAL — Autonomous UI/UX Self-Improvement Loop
01. Objective
Continuously evaluate, critique, refine, and improve the FORGE SIGNAL interface until it reaches a consistently high standard of visual craftsmanship, usability, accessibility, interaction design, and product coherence.
Do not treat the first implementation as the final result.
Do not stop because the application compiles, tests pass, or the interface appears functional.
Working software is the minimum requirement. Exceptional design quality is the objective.
Operate as an autonomous design refinement system using a repeated cycle of:
Observe → Critique → Prioritize → Implement → Verify → Compare → Repeat.
Use DESIGN.md as the governing visual specification throughout every iteration.
02. Source of truth
Before beginning, read:

* DESIGN.md
* CLAUDE-PROMPT.md
* PRD_v0.2.md
* Relevant architecture documentation.
* Existing brand guidelines.
* Existing approved product decisions.
* Current source code and component implementations.
* Relevant user flow and edge-case documentation.
* Supplied visual reference screenshots and links.

The intended creative direction is:
Modern intelligence. Institutional confidence.
The experience should combine:

* The modernity and precision of an AI infrastructure company.
* The sophistication and trustworthiness of a premium financial institution.
* The information hierarchy of professional research software.
* The craftsmanship of a senior product design team.

Do not allow successive iterations to drift away from this direction.
If DESIGN.md conflicts with an approved business, security, accessibility, or technical requirement, preserve the approved requirement and document the conflict.
03. Operate through multiple review perspectives
Evaluate the interface independently from the perspective of each of the following roles.
Creative director
Evaluate:

* Distinctiveness.
* Art direction.
* Brand expression.
* Visual personality.
* Composition.
* Overall sophistication.
* Whether the product resembles generic AI-generated software.

Ask:
Would this design feel credible alongside a well-designed fintech or AI infrastructure company?
Does it have an identifiable visual language?
Senior product designer
Evaluate:

* Information architecture.
* User goals.
* Task efficiency.
* Cognitive load.
* Interaction hierarchy.
* Discoverability.
* Navigation.
* Decision-making support.
* Progressive disclosure.

Ask:
Does every screen help the user accomplish something meaningful?
Can unnecessary steps, decisions, or distractions be removed?
Visual designer
Evaluate:

* Typography.
* Color relationships.
* Alignment.
* Grid consistency.
* Whitespace.
* Information density.
* Optical balance.
* Component proportions.
* Iconography.
* Surface treatments.
* Visual rhythm.

Ask:
Does the design feel deliberately composed, or merely assembled from reusable components?
Research development professional
Evaluate:

* Funding discovery.
* Research alignment.
* Eligibility information.
* Evidence credibility.
* Deadline visibility.
* Opportunity comparison.
* Efficiency.
* Trust.

Ask:
Would I confidently use this product for professional research funding decisions?
Can I understand why an opportunity was recommended?
First-time user
Evaluate:

* Product comprehension.
* Entry points.
* Form clarity.
* Instructions.
* Search configuration.
* Feedback.
* Recovery from errors.

Ask:
Can I understand what the product does and complete a search without external guidance?
Accessibility specialist
Evaluate:

* WCAG 2.2 AA requirements.
* Text and non-text contrast.
* Keyboard navigation.
* Focus management.
* Semantic structure.
* Form labels.
* Screen-reader behavior.
* Responsive reflow.
* Reduced motion.
* Error communication.

Frontend engineer
Evaluate:

* Component reuse.
* Design-token consistency.
* CSS maintainability.
* Responsive implementation.
* Performance.
* Interaction reliability.
* State management.
* Browser behavior.

QA engineer
Evaluate:

* Functional regressions.
* Broken interactions.
* Navigation.
* Edge cases.
* Data integrity.
* Loading behavior.
* Error handling.
* Browser compatibility.

These are distinct review perspectives, not evidence of actual external user testing.
Do not fabricate user research or stakeholder approval.
04. Establish a measurable baseline
Before changing anything:

1. Run the existing application in an isolated development environment.
2. Inspect the actual application.
3. Identify the current routes and functional user flows.
4. Capture baseline screenshots.
5. Run the existing relevant test suite.
6. Record existing functionality and known limitations.
7. Identify which states can be reproduced using recorded data or safe test fixtures.

Capture screenshots at:

* 1920px desktop.
* 1440px desktop.
* 1280px laptop.
* 1024px small desktop.
* 768px tablet.
* 390px mobile.
* 320px narrow mobile.

Capture every relevant active page and meaningful interface state.
Do not execute billable searches.
Do not use real private researcher data.
Do not modify production.
Create a baseline design evaluation using the rubric below.
05. Design quality evaluation rubric
Evaluate each dimension from 0 to 10.
Use specific screenshot evidence, interaction observations, or test results to justify every score.
Do not inflate scores simply because you implemented the design yourself.
Scoring dimensions

1. Visual craftsmanship — 12%
2. Brand distinctiveness — 8%
3. Typography and hierarchy — 10%
4. Color and surface sophistication — 8%
5. Layout, alignment and spacing — 10%
6. Information architecture — 8%
7. Task efficiency and usability — 12%
8. Component and interaction consistency — 8%
9. Responsive design — 6%
10. Accessibility — 8%
11. Edge-case handling — 6%
12. Perceived trust and credibility — 4%

Calculate the weighted overall score out of 100.
Scoring anchors

* 0–3: Broken, confusing, or fundamentally inappropriate.
* 4–5: Functional but visibly inconsistent or generic.
* 6–7: Competent, with identifiable design weaknesses.
* 8: Strong professional quality.
* 9: Highly refined and intentionally art-directed.
* 10: Exceptional quality with no material issues identified within the tested scope.

Scores are internal diagnostic judgments, not independently validated user satisfaction or accessibility certification.
Mark untested dimensions as unverified instead of assigning unsupported high scores.
06. Continuous refinement cycle
Execute the following cycle repeatedly.
Step A — Observe
Open the actual application in a browser using Playwright or another available browser automation tool.
Inspect:

* Full-page screenshots.
* Viewport screenshots.
* Individual components.
* Interactive states.
* Real user flows.
* Responsive behavior.
* Browser console output.
* Relevant accessibility information.

Do not review only the source code.
A technically correct CSS implementation may still produce a visually weak interface.
Step B — Critique
Perform a rigorous design critique against DESIGN.md and the quality rubric.
Identify specific issues.
For every issue, document:

* Page or component.
* Screenshot reference.
* Observed problem.
* User impact.
* Why the current design is inadequate.
* Recommended improvement.
* Expected benefit.
* Implementation risk.
* Priority.

Do not provide vague feedback such as:
"The typography could be better."
Instead provide actionable observations such as:
"The results heading, section heading, and grant title use nearly identical visual weights, making it difficult to distinguish the page hierarchy. Reduce the grant title weight and establish a consistent section-heading scale."
Step C — Prioritize
Classify findings as:
P0 — Functional, accessibility, or trust blocker.
P1 — Significant usability or visual hierarchy problem.
P2 — Component inconsistency or moderate visual weakness.
P3 — Fine visual polish.
Prioritize improvements using:

* User impact.
* Visual impact.
* Frequency of use.
* Implementation effort.
* Regression risk.
* Alignment with DESIGN.md.

Resolve critical issues before decorative refinements.
Step D — Implement
Make a focused batch of improvements.
Prefer cohesive system-level improvements over isolated CSS overrides.
When an issue appears on several screens, fix the underlying component or design token rather than repeatedly patching individual instances.
Preserve working functionality.
Avoid making unrelated changes.
Step E — Verify
Reopen the application.
Repeat the relevant user interactions.
Capture new screenshots at the same viewport dimensions.
Run relevant tests.
Verify:

* The issue was actually resolved.
* No new visual inconsistency was introduced.
* No interaction broke.
* No accessibility regression occurred.
* No functionality was lost.
* The improvement remains consistent with DESIGN.md.

Step F — Compare
Compare the previous and current iterations side by side.
Evaluate whether the change objectively improves the stated issue.
Record:

* Previous screenshot.
* Updated screenshot.
* Problem resolved.
* Remaining weakness.
* Relevant test results.
* Updated design score.

If the change does not improve the experience, revert that change within the isolated working copy.
Do not retain changes merely because effort was spent implementing them.
Step G — Repeat
Reassess the entire affected experience.
Identify remaining weaknesses.
Repeat the cycle until the quality gates are satisfied, the iteration limit is reached, or a genuine blocker requires human approval.
07. Anti-AI visual design detector
During every iteration, explicitly inspect for patterns that make the interface look automatically generated.
Flag:

* Generic gradients.
* Decorative glowing effects.
* Glassmorphism without functional purpose.
* Arbitrary blue-gray backgrounds.
* Excessive border radii.
* Every section wrapped in a card.
* Cards nested inside cards.
* Generic three-column feature grids.
* Repetitive bento layouts.
* Oversized marketing headlines.
* Forced italic serif treatments.
* Unnecessary uppercase labels.
* Excessive pill-shaped components.
* Decorative dashboard metrics.
* Excessive status badges.
* Unnecessary sparkle icons.
* Inconsistent icon families.
* Heavy shadows.
* Random accent colors.
* Inconsistent section widths.
* Excessive whitespace without purpose.
* Excessive visual density without hierarchy.
* Generic AI marketing language.
* Placeholder illustrations.
* Unnecessary animations.
* Components that look interactive but do nothing.
* Repetitive sections with identical visual composition.
* Default component-library styling left unrefined.
* Lack of distinctive brand moments.

For every flagged pattern, determine whether it serves a genuine functional or brand purpose.
Do not remove a pattern automatically if it is intentionally designed and justified.
Replace weak visual conventions with better composition, typography, alignment, restrained color, and meaningful interaction.
Do not turn the product into a bland monochromatic interface in the process.
08. Dedicated color refinement pass
Evaluate the color system as a complete composition rather than individual hexadecimal values.
Use the approved and proposed semantic tokens defined in DESIGN.md.
Inspect:

* Primary brand colors.
* Supporting neutrals.
* Page backgrounds.
* Application surfaces.
* Borders.
* Text colors.
* Primary and secondary actions.
* Links.
* Selected states.
* Hover states.
* Focus states.
* Disabled states.
* Semantic feedback.
* Dark inverse surfaces.
* Signature footer.

Ask:

* Does the palette convey premium institutional confidence?
* Does it feel modern without appearing sterile?
* Is brand color used deliberately?
* Is the relationship between warm and cool neutrals balanced?
* Is coral restrained?
* Are there competing primary action colors?
* Are unnecessary tinted surfaces reducing clarity?
* Are semantic colors distinct from decorative brand colors?
* Does every meaningful text and control combination meet applicable contrast requirements?

Remove redundant colors.
Consolidate arbitrary values into semantic design tokens.
Do not change approved brand assets or fundamental brand colors without authorization.
Do not equate sophistication with low contrast.
09. Dedicated typography refinement pass
Inspect the entire type system.
Evaluate:

* Typeface consistency.
* Heading hierarchy.
* Font weights.
* Font sizes.
* Line heights.
* Letter spacing.
* Optical alignment.
* Paragraph width.
* Table readability.
* Numeric alignment.
* Metadata legibility.
* Responsive scaling.
* Awkward line breaks.
* Text clipping.

Use the approved typefaces.
Create hierarchy through meaningful contrasts in scale and weight.
Avoid oversized headings inside the application.
Avoid making every piece of text semibold.
Ensure secondary text remains readable.
Compare headings, body text, form labels, tables, navigation, tooltips, and footer typography across all pages.
Fix systemic inconsistencies rather than individual text elements.
10. Dedicated spatial refinement pass
Inspect the underlying grid and spatial relationships.
Evaluate:

* Outer page margins.
* Content widths.
* Header alignment.
* Section spacing.
* Form alignment.
* Table alignment.
* Toolbar alignment.
* Component padding.
* Related-element spacing.
* Vertical rhythm.
* Negative space.
* Optical balance.

Use DESIGN.md spacing tokens.
Identify arbitrary spacing values.
Ensure related elements feel grouped and unrelated sections feel distinct.
Do not apply identical spacing between every element.
Use proximity to communicate relationships.
Do not add a container when alignment and whitespace can communicate the same structure.
11. Dedicated interaction refinement pass
Inspect all interactive components.
Test:

* Buttons.
* Navigation links.
* Tabs.
* Filters.
* Dropdowns.
* Inputs.
* Textareas.
* Radio groups.
* Checkboxes.
* Tables.
* Selectable rows.
* Expandable evidence.
* Dialogs.
* Drawers.
* Accordions.
* Calendar controls.
* Export actions.
* Alert review actions.

For every applicable component, verify:

* Default state.
* Hover state.
* Focus-visible state.
* Active or pressed state.
* Selected state.
* Disabled state.
* Loading state.
* Error state.
* Success state.

Ensure every interaction provides immediate and appropriate feedback.
Use motion to communicate state changes, not to decorate the interface.
Respect reduced-motion preferences.
Do not add interaction behaviors unsupported by the existing backend.
12. Dedicated UX flow refinement pass
Walk through the product as a user.
Use browser automation and safe test data.
Flow 1 — First-time discovery
Home → Understand the product → Find funding.
Evaluate comprehension, navigation, copy, entry points, and task initiation.
Flow 2 — Researcher search
Enter researcher information → Establish research areas → Configure constraints → Search → Results.
Evaluate form complexity, validation, required fields, information retention, and processing feedback.
Flow 3 — Project search
Enter project description → Configure supported criteria → Search → Results.
Evaluate clarity and unnecessary friction.
Flow 4 — Opportunity evaluation
Results → Filter → Compare opportunities → Open details → Inspect fit → Verify eligibility → Review evidence.
Evaluate scanning efficiency and decision-making support.
Flow 5 — Deadline planning
Results → Calendar → Inspect deadlines → Export.
Evaluate date clarity, internal versus sponsor deadlines, and export behavior.
Flow 6 — Human review
Select opportunities → Draft alert → Review → Confirm simulated sending.
Evaluate confirmation clarity, error prevention, and feedback.
Flow 7 — Recorded example
Open recorded example → Inspect results → Review supporting evidence → Explore downstream functionality.
Ensure the recorded example cannot be mistaken for a live run.
For every flow, record:

* Number of user actions.
* Unnecessary steps.
* Confusing decisions.
* Dead ends.
* Missing feedback.
* Accessibility problems.
* Context lost during navigation.
* Opportunities to reduce friction.

Do not optimize click count at the expense of necessary verification or informed decision-making.
13. Dedicated edge-case refinement pass
Evaluate every supported loading, error, empty, partial, and recovery state.
At minimum inspect:

* Empty input.
* Invalid input.
* Missing researcher information.
* Unsupported funding source.
* No search performed.
* Search loading.
* Long-running search.
* Network interruption.
* Model unavailable.
* Source unavailable.
* Partial results.
* No matching opportunities.
* Opportunities retrieved but not successfully assessed.
* No results after filtering.
* Missing supporting evidence.
* Unknown eligibility.
* Missing deadline.
* Rolling deadline.
* Archived opportunity.
* Replaced opportunity.
* Budget exhausted.
* Rate limit reached.
* Invalid access code.
* Export failure.
* Missing recipient.
* Invalid recipient.
* Missing confirmation.
* Simulated sending success.
* Simulated sending failure.

For each state, ensure the interface communicates:

1. What happened.
2. What the outcome means.
3. What the user can do next.
4. Whether existing work has been preserved.

Do not present system failure as an absence of relevant funding.
Do not fabricate processing stages or progress percentages.
Do not invent recoverability.
Use fixtures and controlled mocked responses when necessary.
Clearly identify states that cannot be reproduced safely.
14. Dedicated responsive refinement pass
Inspect every active page at all required breakpoints.
Do not assume a desktop interface becomes usable on mobile simply because its elements wrap.
Evaluate:

* Navigation.
* Form widths.
* Input controls.
* Tables.
* Filter controls.
* Grant details.
* Evidence panels.
* Dialogs.
* Calendar.
* Footer.
* Typography.
* Touch targets.
* Horizontal overflow.
* Vertical scrolling.
* Sticky elements.

Check intermediate widths, not only named device sizes.
Mobile layouts should feel independently designed while preserving the same visual system.
Ensure critical information and actions remain accessible.
For the signature footer, inspect the oversized wordmark, navigation grouping, grid transformation, and utility information.
15. Cross-page consistency review
After every major refinement cycle, inspect the entire application again.
Compare:

* Home.
* Find funding.
* Results.
* Opportunity details.
* Calendar.
* Review.
* About.
* Methodology.
* Existing administrative pages.

Ensure:

* Shared headers use the same alignment.
* Navigation behaves consistently.
* Buttons use the same semantic hierarchy.
* Forms share a coherent structure.
* Typography follows one system.
* Spacing follows one system.
* Icons belong to one family.
* Status labels have consistent meaning.
* Similar actions look and behave similarly.
* Error messages follow a common pattern.
* The footer variants belong to the same identity.
* No page feels like it was generated independently.

The product must feel like one application, not a collection of separately designed pages.
16. Reference comparison
Revisit the approved visual references at appropriate points in the refinement process.
Evaluate the product against the underlying design principles:

* Contemporary AI infrastructure aesthetics.
* Premium financial technology.
* Editorial typography.
* Architectural composition.
* Deliberate brand expression.
* Professional enterprise usability.

Do not copy exact layouts.
Do not introduce a new reference during every iteration and cause visual drift.
If a reference is inaccessible, use only verified reference material and the existing DESIGN.md direction.
17. Maintain an improvement log
Create and maintain an isolated project file named:
`DESIGN-REVIEW.md`
Use the following structure.
Iteration

* Iteration number.
* Date.
* Scope.
* Starting quality score.
* Ending quality score.
* Review perspectives used.
* Screenshots inspected.
* Issues identified.
* Improvements implemented.
* Files changed.
* Tests executed.
* Test results.
* Regressions discovered.
* Changes reverted.
* Remaining weaknesses.
* Next iteration priorities.

Issue tracking
For every issue, maintain:
| ID | Page | Issue | Severity | Evidence | Proposed fix | Status | Verification |
Use statuses:

* Identified.
* In progress.
* Resolved.
* Verified.
* Reverted.
* Blocked.
* Deferred.

Do not mark an issue verified until its resolution has been inspected in the rendered application or confirmed through relevant testing.
Score history
Maintain a table comparing each iteration against the baseline.
Use scores to identify progress and weaknesses, not to manufacture a perfect final result.
18. Iteration strategy
Run a minimum of three complete critique-and-refinement cycles when the environment and available work budget permit.
Recommended sequence:
Iteration 1 — Foundation
Focus on:

* Design tokens.
* Color.
* Typography.
* Layout.
* Global navigation.
* Shared components.
* Major AI-generated visual patterns.

Iteration 2 — Product usability
Focus on:

* Funding search.
* Results comparison.
* Opportunity details.
* Evidence presentation.
* Navigation.
* Interaction states.
* Error recovery.

Iteration 3 — Craft and brand
Focus on:

* Optical alignment.
* Composition.
* Typographic details.
* Color balance.
* Signature brand elements.
* Footer.
* Interaction precision.
* Cross-page consistency.

Iteration 4 — Responsive and accessibility
Focus on:

* Mobile.
* Tablet.
* Keyboard navigation.
* Contrast.
* Focus.
* Semantics.
* Edge states.
* Responsive consistency.

Iteration 5 — Final independent critique
Review the entire application as if you are evaluating another designer's work.
Do not defend your previous design decisions simply because you made them.
Identify any remaining material weaknesses and resolve them.
Allow up to eight complete iterations in total.
Do not introduce unnecessary changes merely to satisfy an iteration count.
Stop early if the quality gates are genuinely met after the minimum review cycles.
If tool limits prevent completing the loop, document the current state and exact remaining work.
19. Regression prevention
Before each implementation batch:

* Establish a recoverable checkpoint within the isolated working copy.
* Identify affected routes and components.
* Identify affected functionality.
* Record the relevant baseline screenshots.
* Identify relevant regression tests.

After each batch:

* Run appropriate tests.
* Inspect affected pages.
* Inspect shared components on other pages.
* Verify responsive behavior.
* Verify accessibility.
* Compare screenshots.

Revert individual regressions safely.
Never use destructive Git commands against the original repository.
Do not overwrite unrelated user changes.
Do not alter the working funding engine to resolve a purely visual issue.
20. Quality gates
Do not consider the design complete until all applicable gates pass.
Visual quality

* Internal weighted design score of at least 90/100.
* No evaluated design dimension below 8/10.
* No unresolved material typography inconsistencies.
* No unresolved major color inconsistencies.
* No significant grid or alignment problems.
* No prominent unjustified generic AI-generated design patterns.
* Clear and recognizable FORGE SIGNAL visual identity.

UX quality

* Core user flows successfully tested with safe fixtures or recorded data.
* No known critical dead ends.
* No missing recovery action for supported error states.
* Clear distinction between live and recorded results.
* Clear distinction between research fit and eligibility.
* Easy access to supporting evidence.
* Functional navigation and controls.

Responsive quality

* No unintended page-level horizontal overflow.
* No clipped essential content.
* No overlapping controls.
* Mobile and desktop layouts inspected.
* Relevant intermediate viewport widths inspected.

Accessibility quality

* No unresolved critical accessibility findings within the tested scope.
* Keyboard navigation verified.
* Visible focus states verified.
* Accessible form labels verified.
* Applicable contrast requirements verified.
* Reduced-motion behavior verified where relevant.

Automated accessibility checks are not sufficient to claim full WCAG compliance.
Functional quality

* Existing relevant regression tests pass, or pre-existing failures are documented.
* No known newly introduced functional regressions.
* Citation validation preserved.
* Fit calculations preserved.
* Eligibility logic preserved.
* Calendar and export functionality preserved.
* Simulated alert behavior preserved.
* Budget and rate-limit safeguards preserved.
* No unsupported functionality introduced.

The numerical design score alone cannot override a failed objective quality gate.
21. Stop conditions
Stop the refinement loop when:

* All applicable quality gates pass.
* The maximum iteration limit is reached.
* Further changes have diminishing returns.
* Two consecutive review cycles identify no material new improvement opportunities.
* A necessary change requires owner approval.
* Safe implementation or verification becomes impossible.

If the quality gates are not met, report the remaining weaknesses honestly.
Do not increase scores to justify stopping.
Do not continue making arbitrary cosmetic changes after the design is stable.
22. Safety boundaries
You have autonomy over reversible UI and UX improvements within the approved design specification.
You do not have autonomy to:

* Modify the production deployment.
* Delete the original repository.
* Delete branches or rewrite Git history.
* Merge into main.
* Change approved business logic.
* Change the underlying fit rubric.
* Weaken citation validation.
* Change eligibility rules.
* Introduce persistent researcher profiles.
* Expose private data or secrets.
* Execute paid AI searches.
* Change budget controls.
* Enable real email sending.
* Introduce unsupported funding sources.
* Change fundamental brand identity.
* Install unnecessary or paid dependencies.
* Perform destructive operations.

If a proposed improvement crosses one of these boundaries, document it and request approval.
Otherwise, continue the refinement loop without asking for approval for every minor visual decision.
23. Final report
At the end of the loop, provide:

1. Baseline versus final design score.
2. Iteration-by-iteration improvement summary.
3. Before-and-after screenshots.
4. Page-by-page improvements.
5. Component-level improvements.
6. Color and typography refinements.
7. UX flow improvements.
8. Edge cases tested.
9. Responsive verification.
10. Accessibility findings.
11. Functional regression results.
12. Remaining known issues.
13. Unverified functionality.
14. Modified files.
15. Local preview URL, if available.
16. DESIGN-REVIEW.md.
17. Recommendations requiring human approval.

Provide a clear explanation of why the final design is stronger than the initial implementation.
24. Begin
Read DESIGN.md and inspect the existing application.
Establish the baseline.
Then begin the autonomous UI/UX refinement loop.
Do not stop at recommendations.
Implement, render, inspect, critique, improve, and verify within the authorized isolated environment.
Continue until the defined quality gates are met or a documented stop condition is reached.
The objective is not simply to make the interface look better.
The objective is to create a cohesive, trustworthy, sophisticated, highly usable research intelligence product with the visual craftsmanship of an experienced design team.
How Claude should evaluate each iteration
This is the evaluation framework included in the prompt. You can also use it yourself when reviewing Claude's output.
INTERACTIVE DESIGN SCORECARD
60.0/100
Weighted design assessment
Needs refinement
Visual craftsmanship
12% weight
6/10
Brand distinctiveness
8% weight
6/10
Typography and hierarchy
10% weight
6/10
Color sophistication
8% weight
6/10
Layout and spacing
10% weight
6/10
Information architecture
8% weight
6/10
Task efficiency
12% weight
6/10
Component consistency
8% weight
6/10
Responsive design
6% weight
6/10
Accessibility
8% weight
6/10
Edge-case handling
6% weight
6/10
Trust and credibility
4% weight
6/10
Target: 90/100, with no category below 8.
Reset
Copy assessment
The initial scores are illustrative, not an assessment of the live website. A high score is not a substitute for functional or accessibility testing.
Recommended project structure
Keep the design specification separate from the evolving critique.

```
forge-signal/
├── DESIGN.md             # Visual and interaction source of truth
├── CLAUDE-PROMPT.md      # Initial implementation instructions
├── DESIGN-LOOP.md        # Self-improvement loop
├── DESIGN-REVIEW.md      # Evolving critique and iteration log
├── docs/
│   ├── user-flows.md
│   ├── edge-cases.md
│   └── references/
└── screenshots/
    ├── baseline/
    ├── iteration-01/
    ├── iteration-02/
    ├── iteration-03/
    └── final/
```

This separation is important: `DESIGN.md` should remain relatively stable. Claude should update `DESIGN-REVIEW.md` as it learns from each iteration rather than continually changing the original creative direction.
I've deliberately set a bounded maximum of eight iterations, with explicit quality gates and regression checks. That gives Claude room to improve autonomously without getting caught in endless cosmetic adjustments or making increasingly risky changes to an already working product.
