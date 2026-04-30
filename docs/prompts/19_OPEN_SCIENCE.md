# PROMPT 19 — Open Science

## When to use this prompt

When publishing data, code, papers, or any research artifact. When responding to peer review. When considering an amendment to pre-registration. KEO's scientific contribution depends as much on how openly we work as on what we find.

## Pre-flight

Read `00_CLAUDE.md`, `02_PRE_REGISTRATION.md`.

## Principles

1. **Pre-registration is a contract.** What we pre-registered is what we deliver. Deviations are documented and explained, not buried.
2. **Open by default.** Code, data, methodology, and results are public. Restricted access is the exception with a written reason.
3. **Replicability over reach.** A finding that one team can reproduce in three commands is worth more than a finding that gets a Times mention but can't be checked.
4. **Null results are first-class.** We commit to publishing what we find, including (especially) findings that don't support the original paper's alarming framing.

## What we publish, and where

| Artifact | Venue | License | Cadence |
|----------|-------|---------|---------|
| Code | GitHub (public repo) | MIT | Continuous |
| Code (long-term archive) | Software Heritage | per upstream | Per release |
| Pre-registration | OSF + AEA RCT Registry | CC BY 4.0 | Once + amendments |
| Working paper | NBER WP series | per NBER terms | Phase 5 |
| Working paper (preprint) | arXiv (econ.GN) | CC BY 4.0 | Phase 5 |
| Datasets | Zenodo | CC BY 4.0 (where source allows) | Monthly snapshots |
| Replication packages | Zenodo + GitHub | MIT | Per estimate release |
| Methodology paper | Journal of Econometrics or AEJ:Applied | per journal | Phase 5 |
| Dataset paper | Nature Scientific Data | CC BY 4.0 | Phase 5 |
| Press releases | knowledge-elasticity.org/press | CC BY 4.0 | Per release |

## Pre-registration discipline

The pre-registration document (`02_PRE_REGISTRATION.md`) is locked before any analysis runs. After it's locked:

### What we can do without an amendment
- Run any pre-registered specification.
- Run any pre-registered robustness check.
- Run new exploratory analyses, clearly labeled as exploratory in all outputs.

### What requires an amendment
- Adding a specification we'll treat as primary.
- Removing a pre-registered specification.
- Changing the operational definition of an effort proxy.
- Changing the AI capability index methodology.
- Adding a domain.
- Changing the multiple-testing correction.

### Amendment process

1. **Draft** the amendment in `docs/decisions/preregamendment-<YYYYMMDD>-<short-name>.md`. Format:
   - What is changing.
   - Why (with sufficient detail that an external reviewer can evaluate the reason).
   - Whether the change is informed by results we've already seen (this matters enormously).
   - Sign-off from PI and econometrician.
2. **Update** the OSF pre-registration with a new version. Old version remains visible.
3. **Disclose** the amendment in any paper or release that contains affected analyses.

Hidden amendments are research misconduct. Visible amendments are normal science.

## Replication packages

Per estimate published, we generate a replication package (per `11_MODULE_ESTIMATION.md`). The package is:

- Posted to Zenodo with a DOI on every public estimate refresh.
- Archived on Software Heritage.
- Tested by an external reviewer before phase 5 paper submission.
- Linked from the relevant dashboard page.

Each package contains:

```
keo-replication-<estimate_id>/
├── README.md                      # high-level overview, one-command usage
├── reproduce.sh                   # the one command
├── manifest.json                  # versions, hashes, dependencies
├── code/                          # frozen at the commit SHA
│   └── ...
├── data/
│   ├── inputs/                    # the exact panel input
│   └── expected-outputs/          # what the result should be
├── docker/
│   └── Dockerfile.frozen          # rebuilds the exact runtime
├── docs/
│   └── methodology.pdf            # snapshot of methodology at this point
└── CITATION.cff
```

`reproduce.sh`:
1. Builds the Docker image from `Dockerfile.frozen`.
2. Mounts inputs.
3. Runs the analysis.
4. Compares outputs to expected.
5. Exits 0 on match, non-zero on mismatch.

External reviewers run `reproduce.sh` before paper submission. If it doesn't reproduce, that's a release-blocking bug.

## Working paper publication

### Pre-print first

Phase 5: working paper goes to arXiv (econ.GN) and NBER simultaneously. Public.

### Author copies to original AKO authors

Per phase 7 commitments, AKO authors receive:
- Full draft 2 weeks before NBER posting.
- Right to suggest corrections (factual or interpretive) we'll consider.
- Invitation to write a companion piece if they wish.
- Their feedback is acknowledged in the final paper, accepted or rejected with reasons.

This is a courtesy and a strategy. Empirical work that surprises a theoretical paper is more credible when the theoretical authors had advance access.

### Journal submission

After NBER posting and a 30-day window for community feedback, we submit to a top journal. Submissions are sequential (don't simultaneously submit to multiple journals).

### Peer review

Referee reports are confidential to the authors and editor. We respect that confidentiality even if the report is unflattering. Our response document, however, is published with the final paper as a supplementary file (per the journal's policy).

### Press

Press release coordinated with the publishing institution (NBER, the journal, Sama.ac for institutional support). Embargo respected.

We do not exaggerate findings to journalists. If a journalist asks "Is AI causing us to forget how to think?" we answer honestly with the data we have, even if the honest answer is less exciting than the framing suggests.

## Data publishing

Monthly snapshot to Zenodo. Each snapshot:

- Has a unique DOI.
- Contains all derived data current as of the first business day of the month.
- Is immutable once published.
- Is referenced by URL+DOI from the dashboard.

For users to cite a specific state of the data, they cite the corresponding snapshot DOI. The dashboard's "Cite this page" affordance generates a citation pointing to the most recent snapshot.

## Code publishing

The full repository is public from phase 1, day 1. Decisions visible in real time. No "we'll open-source it later" — that always means "never."

License: MIT for all original code. Where source code incorporates third-party code under a different license, that license is preserved in the relevant directory and noted in `LICENSES.md`.

Releases are tagged with semantic versions (`v0.1`, `v0.2`, ..., `v1.0` at phase 6). Each release has:
- A changelog entry.
- A Software Heritage archive trigger.
- A Zenodo release with DOI (auto-triggered by GitHub release).

## Methodology transparency

The methodology page on the dashboard is the public face of our identification strategy. It includes:

- Plain-English summary of the model.
- Step-by-step derivation of estimating equations.
- Explicit identifying assumptions, with the falsification test for each.
- Calibration sensitivity (the interactive slider).
- Pre-registration link with current version.
- Amendments log.

This is an editorial document as much as a technical one. Editorial review by PI and econometrician before public update.

## Citations and attribution

Every page on the dashboard has a "Cite this page" affordance generating BibTeX, APA, and plain-text citations. The citation includes:

- Project authors.
- Page or estimate title.
- Date of access.
- Persistent URL.
- DOI of the data snapshot referenced.

For our derivative use of source data: every page using Stack Overflow data links to the original site and dump. Wikipedia data attributes Wikimedia. OpenAlex data attributes OpenAlex. And so on. Attribution is at the appropriate place — the bottom of relevant pages, the API documentation, the data sources page — not buried in a footer no one reads.

## Engagement with the AKO authors

Documented in `docs/research/akotriaging_<date>.md` for each interaction.

The relationship is collegial:
- We are testing their model. We are not adversarial.
- Their input is taken seriously. We respond in writing to specific concerns.
- Disagreements are presented as open scientific debate, not as "we're right and they're wrong."

If we find ε > 4 in a domain — supporting their model — we say so prominently. If we find ε < 4 across the board — not supporting their alarming framing — we say that prominently too. Honesty serves the field, regardless of direction.

## Hand-off

For every public-facing release:

- [ ] License of all components confirmed and documented.
- [ ] Citation files (`CITATION.cff`) up to date.
- [ ] Replication package generated and tested.
- [ ] Snapshot DOI minted on Zenodo.
- [ ] Working paper / press release reviewed by editorial team.
- [ ] Original AKO authors notified per their right of advance review.
- [ ] CHANGELOG.md updated.
- [ ] Pre-registration amendments (if any) disclosed.

Then publish.
