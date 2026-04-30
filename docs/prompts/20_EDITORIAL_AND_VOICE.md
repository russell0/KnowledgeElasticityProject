# PROMPT 20 — Editorial and Voice

## When to use this prompt

When writing anything that will be read by a human outside the engineering team. Dashboard copy, paper drafts, press releases, status-page updates, README files, response to reviewers, public blog posts. The voice is uniform across surfaces because the credibility is.

## Pre-flight

Read `01_DESIGN_SYSTEM.md` (the Voice and Editorial Standards section). This document expands on those principles.

## Audiences, in priority order

1. **Skeptical empirical economist.** Will read the paper and try to find the spec that flips the sign. Writes for them: precision, full reporting, defensible identification.
2. **Policy-oriented reader.** Wants to know what to do. Writes for them: clear thresholds, concrete recommendations, honest about what's uncertain.
3. **Curious technical generalist.** Knows what regression is, doesn't know what TWFE is. Writes for them: jargon defined inline, links to longer explanations, no condescension.
4. **Journalist on a deadline.** Wants the headline number and the soundbite. Writes for them: a one-sentence summary at the top of every release, a press-friendly methods primer, no surprises.

We don't optimize for any one of these at the expense of another. The same dashboard serves all four.

## Tone

- **Confident but never triumphal.** "We estimate ε̂ = 0.83" not "We've discovered that ε̂ = 0.83!"
- **Humble about limits.** Every claim paired with its caveat in the same paragraph or the immediately following sentence.
- **Plain English first.** Statistical jargon is allowed; it's defined inline the first time it appears on each page.
- **Active voice.** "We estimate," not "estimates were obtained."
- **First person plural for the project ("we"), first person singular only in personal post-mortems.**
- **Past tense for completed analyses, present tense for ongoing infrastructure.**

## Structure

### Headlines

Lead with the finding, not the framing. 

> **Good:** "Across eight knowledge domains, effort elasticity is well below the AKO collapse threshold."
>
> **Bad:** "New research raises questions about a controversial AI claim."

### Ledes

The first paragraph of any document delivers the news. The reader who reads only the lede walks away with the most important fact.

### Caveats

Caveats appear close to the claims they qualify. Don't bury limitations in a footnote section reached only by determined readers.

### Numbers

Round to 2 decimal places in prose. Use full precision in tables where appropriate.

> **Good:** "The estimate is 0.83 (95% CI: 0.61, 1.05)."
>
> **Bad:** "The estimate is 0.832418 (95% CI: 0.610284, 1.050917)."

Use percentages where they aid intuition; absolute values where they don't.

### Confidence intervals

Always 95% by default. Always reported as "(95% CI: lower, upper)" — not "± SE" in user-facing writing. Standard errors are for the methods section, not the lede.

## Words we use

- effort, learning, knowledge commons, specification, identification, pre-registered, robustness, threshold, regime, elasticity, capability, proxy
- estimate, find, observe, measure
- consistent with, contrary to, not supported by
- Acemoglu–Kong–Ozdaglar (full name on first use, AKO thereafter)
- working paper, peer-reviewed publication, replication

## Words we avoid

- "AI safety," "alignment," "x-risk" (we are doing measurement, not prophecy; these terms invoke a community we are adjacent to but not part of)
- "Disrupt," "revolution," "game-changer," any startup-speak
- "Just," "simply," "obviously" (condescension)
- "Unprecedented," "shocking," "staggering" (hyperbole)
- "Crisis," "collapse" outside of the paper-specific term "knowledge collapse"
- "Prove," "demonstrates" — empirical work establishes evidence; it doesn't prove
- "Significant" without qualification (use "statistically significant" or "substantively significant" explicitly)
- "Cause" without identification language (use "we estimate the effect of," "we identify a causal effect via," etc.)
- "AI" as an undifferentiated mass noun where specificity helps ("the November 2022 ChatGPT release," not "the rise of AI")

## Citation conventions

In writing, cite as Author (Year). In bibliographies, follow the journal's style. In code comments and internal docs, use a short tag like `[AKO 2026]`.

When citing the AKO paper:
- Full first reference: Acemoglu, Kong, and Ozdaglar (2026), "AI, Human Cognition and Knowledge Collapse," NBER Working Paper 34910.
- Subsequent: Acemoglu et al. (2026) or AKO.

## Common writing situations

### Dashboard copy

Tight. Every paragraph earns its place. Each domain page has at most:
- A 1-sentence finding statement.
- A 2–3 sentence interpretation.
- A 3–7 item caveats list.

If you find yourself writing more, you're writing the working paper, not the dashboard.

### Press releases

Max 500 words. Structure:
- 1-paragraph lede with the headline finding.
- 1 paragraph on the question being asked and why it matters.
- 1 paragraph on findings.
- 1 paragraph on caveats and what we don't conclude.
- 1 paragraph on methodology and replication.
- Contact info.
- Quotable lines from PI suitable for direct attribution.

### Working paper

Standard NBER WP structure. Length 50–60 pages. Every section reviewed by the econometrician for technical accuracy and at least one non-specialist reader for clarity.

### Status page updates

Short. Factual. No corporate-speak.

> **Good:** "API is returning 5xx errors on /api/v1/domains/swe. We've identified a database connection issue and are scaling up. Updates every 30 minutes."
>
> **Bad:** "We're aware that some users may be experiencing intermittent connectivity issues with our platform. Our team is actively investigating and we appreciate your patience."

### Response to reviewers

Format every response as:
- Reviewer comment (verbatim).
- Our response (clear, substantive).
- Action taken (with line numbers in revised manuscript).

Disagree where appropriate. Be respectful. Don't capitulate to bad reviews.

### Internal post-mortems

Direct, blameless, action-oriented. No defensive language. No performative apologies. Real action items with owners.

## Editorial workflow

Public-facing copy goes through:

1. **Drafting** by the relevant analyst or engineer.
2. **Technical review** by the PI for accuracy.
3. **Methods review** by the econometrician (for analytical claims).
4. **Plain-language review** by a non-specialist (recruited via professional network).
5. **Final pass** for typos and consistency.

Allow a full week for steps 2–5 on any major release.

## Style cheatsheet

- **Oxford comma:** yes.
- **Em dashes:** yes — like this — used sparingly.
- **Quotation marks:** smart quotes ("like this"), not straight quotes ("like this").
- **Hyphens:** in compound modifiers ("effort-elasticity estimate"); not when after a noun ("the estimate of effort elasticity").
- **Numbers under 10:** spelled out unless in a sentence with a number ≥ 10 ("we measured eight domains" / "we measured 8 of 12 domains").
- **Decimals:** with leading zero (0.83, not .83).
- **Percentages:** number plus percent sign, no space (40%, not 40 %).
- **Dates:** April 27, 2026 in body prose; 2026-04-27 in code and tables.
- **Times:** 24-hour UTC in technical contexts; 12-hour with timezone in user-facing.

## Hand-off

Before any public release of writing:

- [ ] Read aloud once. If it doesn't sound like a person speaking, revise.
- [ ] Spell-check.
- [ ] All numbers reproduce from current data.
- [ ] All claims paired with caveats.
- [ ] No banned words.
- [ ] Tone calibrated to the audience.
- [ ] Reviewed by at least one other team member.

Then ship.
