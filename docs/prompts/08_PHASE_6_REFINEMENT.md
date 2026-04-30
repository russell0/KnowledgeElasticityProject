# PROMPT 08 — Phase 6: Refinement & Sustainability (Months 19–24)

## Context to load before starting

- All previous prompts and deliverables
- Peer review feedback on the working paper (referee reports)
- AKO author response if any

## Your goal in this phase

Respond to peer review. Refine methodology where reviewers identify gaps. Plan for KEO's life beyond the initial 24-month grant.

## What you build in phase 6

### 6.1 Peer review response

For each referee report:
- Document every comment in `docs/research/referee_responses/round1_R<n>.md`.
- For each comment: classify as (a) we agree and will change, (b) we disagree and will defend, (c) we acknowledge and add a caveat.
- Implement the changes.
- Update the working paper with revised version.
- Resubmit.

This is the bulk of the work in months 19–21.

### 6.2 Methodological refinements

Likely areas where refinements emerge:

**Capability index improvements:**
- More benchmark coverage if reviewers identify gaps.
- Better adoption signal if better data emerges (some firms may agree to share telemetry).
- Refined expert assessment instrument if response patterns suggest issues.

**Specification additions:**
- If a reviewer suggests a specification we hadn't considered and it's reasonable, add it as a robustness check (not a new primary).
- Document the addition as an amendment to pre-registration.

**Caveat additions:**
- New confounders identified by reviewers get added to the relevant caveat panels.

### 6.3 Domain refinements

Reviewers may push back on specific domain operationalizations:

- "Is Stack Overflow really a good proxy for software engineering effort?"
- "How do you handle academic publishing's slow timeline?"
- "Is your medicine analysis biased by specialty heterogeneity?"

For each domain, prepare a structured defense + acknowledgment of limits. Some of these become permanent additions to the caveat panels.

### 6.4 Cross-domain synthesis

A new analytical product for phase 6: a unified narrative across all domains.

Output: `docs/research/cross_domain_synthesis.md` and a corresponding public-facing essay at `/findings`.

This essay answers, in plain English:
- Across the eight domains, what is the typical effort response to AI rollouts?
- Is there evidence of ε exceeding 4 in any domain?
- How does this compare to AKO's predictions?
- What does this mean for policy?
- What are we not measuring?

The essay is written for a general audience (think: a thoughtful Atlantic reader, not an economist). It does not replace the working paper; it complements it.

### 6.5 Domain expansion (if peer reviewers demand)

Some reviewers may say "you only cover eight domains, the result might differ in others." If a credible expansion is feasible (good data, good identification), pre-register it as an amendment and execute. Likely candidates:
- Game development / esports analysis
- Translation / linguistics
- Music composition (with very real concerns about whether AI substitutes for or complements human effort)
- Visual art (similarly fraught but interesting)

These are clearly secondary domains, not co-equal to the original eight. Treat them as appendix material in the second-round paper if added.

### 6.6 Sustainability planning

KEO's value depreciates if it isn't maintained. Plan for what happens after the initial grant.

**Options to evaluate:**
1. Foundation funding (Hewlett, Sloan, Knight, MacArthur, Open Philanthropy). Approach in months 20–22.
2. University hosting (PI affiliation with an institution that adopts KEO as a public-facing project).
3. Non-profit incorporation. KEO becomes its own 501(c)(3) with a small board.
4. Industry sponsorship from AI companies (with strict independence agreements). This is the option most likely to compromise credibility; treat carefully.

**Cost model post-grant:**
Maintenance-only mode (no domain expansion, but quarterly estimate refresh):
- Compute and infrastructure: ~$2,000/month.
- Expert honoraria: ~$2,000/quarter.
- Part-time research engineer (0.5 FTE): ~$80,000/year.
- Total: ~$110,000/year.

This is achievable from a single foundation grant or modest endowment.

### 6.7 Open-source community

By phase 6, the codebase is mature. Position KEO as an open-source research project that other groups can fork:

- Tag a v1.0 release.
- Write a "Forking KEO for your domain" guide. Other researchers can adapt the framework to measure elasticity in domains we don't cover.
- Create a `awesome-knowledge-elasticity` style list of derivative projects.
- Encourage citations: every published derivative gets a backlink from KEO.

### 6.8 Long-term archives

Ensure KEO's output survives even if the project shuts down:

- All papers on NBER and arXiv (open-access).
- All data on Zenodo and OSF.
- All code mirrored to Software Heritage.
- Wayback Machine snapshots of every dashboard release.

### 6.9 Final report

In month 24, produce the project's final report covering:
- Goals stated at the outset.
- What was delivered.
- Findings and their interpretations.
- Lessons learned.
- Recommendations for future work.

This is published publicly and submitted to the funders.

## Success criteria for phase 6

- [ ] Peer review responded to with revised submission.
- [ ] At least one journal acceptance secured (or strong revise-and-resubmit indicating likely acceptance).
- [ ] Cross-domain synthesis essay published.
- [ ] Sustainability plan secured (committed funding for continuation OR clear plan to wind down responsibly).
- [ ] v1.0 tagged release with full open-source guide.
- [ ] Long-term archives in place.
- [ ] Final report published.

## What NOT to do in phase 6

- Don't accept reviewer demands that compromise honesty. If a reviewer wants you to soften an honest finding, defend it.
- Don't extend project scope without a corresponding sustainability plan.
- Don't promise future updates the project can't credibly deliver.

## Hand-off

When phase 6 is complete, KEO is mature. The PI's involvement transitions to advisory. The project either:
- Continues with new funding and team, OR
- Goes into long-term archive mode with the dashboard remaining live but no new analyses.

Either outcome is acceptable if executed honestly.

File a final issue: `[PHASE-6-COMPLETE] Project conclusion`. Document the next chapter of the project.
