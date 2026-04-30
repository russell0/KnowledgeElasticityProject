# PROMPT 06 — Phase 4: Domain Expansion (Months 9–12)

## Context to load before starting

- `00_CLAUDE.md`
- All deliverables from phases 1–3
- Post-launch feedback log

## Your goal in this phase

Add three more domains: statistics, academic research, encyclopedic knowledge. Productionize the Wikipedia and OpenAlex pipelines, which are larger and more complex than the Stack Exchange and arXiv pipelines built earlier. Operationalize the quarterly expert assessment system. Run the first cross-domain comparison and ship the cross-domain visualization to the dashboard.

Phase 4 success means: 5 of 8 domains live, expert assessment system operating quarterly, cross-domain comparison visualization launched.

## What you build in phase 4

### 4.1 Wikipedia ingestion

In `ingestion/adapters/wikipedia/`:

**Scope:**
- Wikipedia full-history dumps from Wikimedia (~30GB compressed, monthly).
- Per-page edit counts, editor counts, edit depth.
- Pageview API integration for measuring demand.
- Topic classification using the existing Wikipedia category graph.

**Challenges this introduces:**
- Volume. Full dumps don't fit in memory. Stream parsing required.
- Topic classification. We need to map articles to our domain taxonomy. Use the existing Wikipedia category graph + manual review of category boundaries documented in `analytics/capability_index/wikipedia_topic_map.yaml`.
- Vandalism and bot edits. Filter using the standard `bot=true` flag and a bot-account denylist maintained by Wikimedia.

**Implementation:**
- Streaming XML parser with `lxml.etree.iterparse`.
- Materialize per-month aggregates per topic.
- Write to PostgreSQL `staging_wikipedia.*`.
- Tests against a 10MB synthetic dump fixture.

**Cost:**
- Storage of raw dumps: ~30GB × 60 months = 1.8TB. Use S3 Glacier IR for archives older than 90 days.

### 4.2 OpenAlex ingestion

In `ingestion/adapters/openalex/`:

**Scope:**
- OpenAlex S3 snapshot integration (~330GB compressed).
- Monthly publication counts by concept.
- Citation patterns over time.
- Novel-claim density via NLP extraction (later phase enhancement; phase 4 ships counts).

**Implementation:**
- Pull snapshot diffs monthly.
- Materialize aggregates per concept.
- Map concepts to domains via `analytics/capability_index/openalex_concept_map.yaml`.

**Cost:**
- Storage: similar order to Wikipedia.
- Compute: extraction is CPU-heavy. Run nightly on EC2 spot instances.

### 4.3 Domain pipelines

For each new domain (stats, acad, enc):

- Effort proxy aggregation in dbt.
- Capability index components specific to the domain.
- Run all pre-registered specifications.
- Internal report `docs/research/{domain}_phase4_report.md`.
- Domain detail page populated in the frontend.
- Caveat panel authored by the analyst.
- Reproduction bundle archived.

### 4.4 Expert assessment system

The capability index pre-registration includes a quarterly survey of 8 domain experts per domain. Phase 4 stands this up.

**Process:**
- Outreach: identify and recruit 64 experts (8 per domain). Use professional networks, academic listings, professional associations.
- Compensation: $150 per quarterly response. Payment via Stripe or institutional reimbursement.
- Survey: a single Pydantic-validated form asking the standardized question. Hosted at `experts.knowledge-elasticity.org` with magic-link auth.
- Cadence: quarterly, with reminder emails 14, 7, and 1 day before deadline.

**Implementation:**
- Survey app in `apps/expert-survey/` (separate Next.js project to avoid public-dashboard contamination).
- Auth via magic links. No passwords. Sessions expire on submission.
- Results write to PostgreSQL `expert_assessments` table.
- Median computation in dbt `int_capability_components`.
- Privacy: experts' identities are not public; only aggregate medians are. Individual responses are encrypted at rest.

**Backup plan:**
If response rate drops below 75% in a quarter for any domain, supplement with one additional advisor recruited via Sama.ac network.

### 4.5 Cross-domain comparison

Build the cross-domain visualization:

**Component: scatter plot of effort change vs capability change**
- X-axis: change in AI capability index between pre-AI baseline and latest period.
- Y-axis: change in log(effort) between same periods.
- Each point: one (domain, time period) observation.
- Slope of regression line through the points = aggregate elasticity estimate.
- Threshold line at slope = 4.
- Domains color-coded per the Okabe-Ito palette.

**Component: parallel time series**
- Eight effort time series stacked vertically, sharing x-axis.
- Each row is one domain.
- AI rollout markers ghosted across all rows.

**Component: domain-comparison tool**
- Two dropdowns. Pick any two domains. The page shows side-by-side effort and capability time series, plus a comparative analysis paragraph generated from a structured template.

These components live on a new page `/compare`. Linked prominently from the homepage starting in this phase.

### 4.6 Cross-domain estimation

In `analytics/elasticity/cross_domain.py`:
- Pooled estimation across all domains with domain fixed effects.
- Random-coefficient model allowing ε to vary by domain.
- Test for heterogeneity: do we have evidence that ε differs significantly across domains?
- Report results as both pooled and domain-specific estimates with explicit comparison.

This estimation is exploratory in phase 4. It becomes pre-registered in any amendment if results warrant.

### 4.7 Reddit ingestion

Reddit is the trickiest source because of API restrictions post-2023. Build the adapter to use:
- Pushshift/Academic Torrents archive for historical data through 2023.
- ArcticShift API or similar for forward-looking data.
- Document the data quality break carefully — the post-2023 data is qualitatively different and our analysis must handle this.

Reddit data feeds the customer support domain (built in phase 5) but the ingestion can start now.

### 4.8 API enhancements

- Bulk download endpoints. Researchers can download the full panel as Parquet.
- Diff endpoints. Get all changes since a given timestamp.
- Webhook subscriptions for academic users who want notification when new estimates land.

### 4.9 Editorial maintenance

Every domain page is reviewed by the relevant analyst monthly to:
- Update the caveat panel if new confounders emerge.
- Update the analyst notes accompanying charts.
- Verify that automated annotations (AI rollout markers, etc.) remain accurate.

This is editorial work, not engineering. Budget time for it.

### 4.10 Stakeholder engagement

In month 12, share preliminary results with original AKO authors per phase 7 commitments:
- Send the working paper draft outline.
- Share access to a private review build of the dashboard.
- Schedule a video call to discuss methodology and findings.
- Document the conversation in `docs/research/akotriaging_2026Q4.md`.

Their feedback is taken seriously. If they identify a methodological issue we accept, file an amendment to pre-registration and reflect in the next release.

## Success criteria for phase 4

- [ ] Five domains live (swe, math, stats, acad, enc).
- [ ] Wikipedia and OpenAlex ingestion running monthly without intervention.
- [ ] First quarterly expert assessment cycle completed with ≥ 75% response rate.
- [ ] Cross-domain comparison page launched.
- [ ] Cross-domain estimation results documented in `docs/research/cross_domain_phase4.md`.
- [ ] Reddit historical archive ingested and ready for phase 5.
- [ ] AKO author preliminary review meeting completed.

## What NOT to do in phase 4

- Don't add a sixth+ domain. Phase 5 handles those.
- Don't change pre-registered specifications.
- Don't redesign the dashboard. Iteration on copy and analyst notes is fine; structural redesign requires a separate decision.
- Don't enable user comments, accounts, or any social feature.

## Hand-off

When phase 4 is complete, file an issue titled `[PHASE-4-COMPLETE] Domain expansion milestone`. Include status of all five domains, expert system metrics, cross-domain findings.

Then stop. Phase 5 begins after PI sign-off.
