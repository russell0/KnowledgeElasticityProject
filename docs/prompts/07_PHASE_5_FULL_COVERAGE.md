# PROMPT 07 — Phase 5: Full Coverage & Working Paper (Months 13–18)

## Context to load before starting

- All previous prompts and deliverables
- AKO author feedback from phase 4 review meeting

## Your goal in this phase

Complete the eight-domain coverage by adding medicine, law, and customer support — the three hardest domains because of data licensing, expert recruitment, and proxy-construction challenges. Draft and submit the working paper. Submit to NBER Working Paper series and at least two top economics journals.

This is the academic-output-heavy phase. The dashboard work is incremental; the writing work is dominant.

## What you build in phase 5

### 5.1 Medicine domain

**Effort proxies:**
- PubMed publication counts by MeSH category. Free, well-documented, comprehensive.
- UpToDate edit volumes IF a research license can be obtained. Budget includes $3,000 for licensing attempts.
- Stack Exchange Medical Sciences as a tertiary check.

**Capability index:**
- MedQA, MultiMedQA benchmarks.
- Med-PaLM 2 performance over time.
- Stanford AI Index reports on AI in medicine.
- Expert assessments from clinical informaticists.

**Special challenges:**
- Specialty-level heterogeneity. AI capability varies enormously across radiology, pathology, primary care, surgery, mental health. Phase 5 publishes an aggregate medicine estimate and a specialty-level analysis as exploratory.
- Adoption lag. Medical AI deployment is slow. Adjust expectations: capability index changes precede effort changes by months to years.

**Recruitment:**
PI's clinical AI background (Sama Therapeutics, NYU McSilver) provides the network for expert recruitment. Document each expert's relevant background in the (private) expert directory.

### 5.2 Law domain

**Effort proxies:**
- CourtListener federal opinion counts.
- Westlaw or Lexis citation patterns IF licensing permits. Budget for licensing attempts.
- Law.SE post volumes.

**Capability index:**
- LegalBench performance.
- Bar Exam pass rates by frontier models.
- Adoption surveys from American Lawyer / ABA.
- Harvey AI, Lexis+ AI, CoCounsel rollout dates.

**Special challenges:**
- Jurisdiction-level variation. Federal vs. state, common-law vs. civil-law, varying AI tool adoption by firm size. Phase 5 publishes federal-only as primary; state-level as exploratory.
- Adoption is gated by professional rules. Bar associations have limited AI adoption. The capability index must distinguish capability from permitted use.

### 5.3 Customer support domain

**Effort proxies:**
- Reddit subreddit activity for product-support communities.
- Public forum post counts on companies that maintain open community forums.
- Stack Overflow questions tagged with product-vendor names.

**Capability index:**
- Less standardized benchmarks. Construct a custom index from:
  - Customer-service-specific evaluations (e.g., the BeyondAcc benchmark).
  - Adoption indicators from Salesforce, Zendesk industry reports.
  - Expert assessments from CX professionals.

**Special challenges:**
- Most customer support data is proprietary. We rely on the limited public proxies above. Document this constraint prominently.
- Rapid AI adoption in this domain (since 2023) gives us a clearer signal but a shorter post-AI period to estimate over.

### 5.4 Working paper draft

In `docs/research/working_paper/`, draft the paper:

**Structure (target 50–60 pages):**
1. Introduction (3 pages) — research question, why it matters, what we find.
2. The AKO Model (4 pages) — concise summary, focusing on the empirically testable predictions.
3. Identification Strategy (8 pages) — full derivation from FOC to estimating equation, identification arguments, threats to validity.
4. Data (10 pages) — eight domains, effort proxies, AI capability index construction, summary statistics.
5. Results (15 pages) — domain-by-domain estimates, robustness checks, cross-domain analysis, comparison to AKO predictions.
6. Discussion (5 pages) — what the results mean, limitations, contrast with AKO's policy framing.
7. Conclusion (2 pages).
8. References, appendices, replication materials index.

**Writing process:**
- PI drafts each section.
- Econometrician reviews methods sections.
- External advisor (recruited via Sama.ac and academic networks) provides one round of pre-submission feedback.
- AKO authors receive a courtesy copy and have right of first response (per phase 7 commitments).

**Key results to communicate:**
- The eight domain-specific ε̂ estimates.
- Cross-domain pooled estimate.
- Interpretation: where does each domain sit relative to ε = 4?
- What this means for policy: investment in knowledge commons (the I parameter) is unambiguously beneficial; AI precision regulation lacks empirical grounding for any measured domain (or — if ε > 4 in some domain — becomes urgent for that domain).
- Honest discussion of what we cannot conclude. Eight domains is not the universe. The model's other assumptions (∆I = 0, short-lived agents) remain unaddressed.

### 5.5 Submission strategy

**NBER Working Paper:** Submit upon working paper completion (~month 14). Get a WP number. Use it in subsequent communications.

**Conference circuit:**
- NBER Summer Institute (typically deadline March, conference July).
- ASSA Annual Meeting (typically deadline May, conference January).
- ICML / NeurIPS (timing varies; aim for the ML4Econ workshops if mainline rejects).

**Journal targets:**
- First submission: Quarterly Journal of Economics or American Economic Review.
- Backup tier: Journal of Political Economy, Review of Economic Studies.
- Field journals: Journal of Public Economics, AEJ: Applied Economics if appropriate.

**Replication package:**
For journal submission, prepare a complete replication package:
- All raw data archived to Zenodo with DOI.
- All code at the relevant git tag.
- A `REPLICATION.md` with one-command instructions.
- Tested by an external reviewer before submission.

### 5.6 Methodology companion paper

A second paper documenting the AI capability index construction methodology, targeted for Journal of Econometrics or AEJ:Applied. This paper is shorter (~25 pages) and focuses entirely on the index methodology so it can be cited and reused by other AI-economics researchers.

Draft completion: month 17. Submission: month 18.

### 5.7 Dataset paper

A third paper for Nature Scientific Data documenting the public release of all derived datasets. ~10 pages including data dictionaries. Submission: month 18.

### 5.8 Public dashboard updates

The dashboard now hosts all eight domains. Updates this phase:

- Final layout polish based on six months of user feedback.
- Add `/paper` page linking to the NBER WP, all replication materials, all preprints.
- Add a "What's new" page showing chronological updates to estimates and methodology.
- Add an RSS feed.
- Add an opt-in email list for major-update notifications (use Listmonk or similar self-hosted).

### 5.9 Press and policy outreach

In month 16, after working paper is on NBER but before journal acceptance:

- Coordinated press release with Sama.ac.
- Briefings for: NIST AI Safety Institute, OSTP, EU AI Office, UK AISI, relevant Congressional staff.
- Op-ed in a major outlet by PI explaining the findings in plain English.
- Podcast appearances if relevant (econtalk, lex fridman if appropriate).

The framing for policy outreach is: "We tested a major theoretical claim about AI risk and the data don't support the alarming version. The substantive policy lever — investment in knowledge commons — is robust under all interpretations of the data."

If results indicate ε > 4 in any domain, the framing inverts: "We found empirical support for the AKO collapse condition in [domain]. Policy attention should focus there."

### 5.10 Maintenance and governance

By month 18, KEO has been operational for nearly a year. Establish:

- Monthly cadence: estimate refresh.
- Quarterly cadence: expert assessment.
- Annual cadence: methodology review, possibly with external panel.
- Bug bounty program for security issues.
- Public roadmap with proposed enhancements voted on by the community.

## Success criteria for phase 5

- [ ] All eight domains live and reporting estimates.
- [ ] Working paper drafted and on NBER WP series.
- [ ] Submitted to a top economics journal.
- [ ] Methodology and dataset papers drafted and submitted.
- [ ] At least three press placements for the launch of the working paper.
- [ ] At least two policy briefings completed.
- [ ] Replication package tested and accessible.
- [ ] AKO authors received the working paper draft and had right of first response (whether they exercised it or not).
- [ ] Operational cadence (monthly/quarterly/annual) established and documented.

## What NOT to do in phase 5

- Don't tone down findings to please any audience. Honest results are non-negotiable.
- Don't add domains beyond the eight without amendment.
- Don't shortcut the replication package. Future credibility depends on this.
- Don't neglect the dashboard. The paper drives traffic; the dashboard converts traffic into trust.

## Hand-off

When phase 5 is complete, file an issue titled `[PHASE-5-COMPLETE] Working paper milestone`. Include all submission details, press coverage, policy engagement.

Then stop. Phase 6 (refinement and sustainability) begins after the first round of peer review feedback arrives.
