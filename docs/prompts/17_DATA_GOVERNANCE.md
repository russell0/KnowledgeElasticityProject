# PROMPT 17 — Data Governance

## When to use this prompt

When working with any data source, when designing storage, when handling expert-survey responses, or when preparing data for public release. The KEO project's credibility rests in part on rigorous data handling.

## Pre-flight

Read `00_CLAUDE.md`. Read the data sources documentation in `docs/data_sources/`.

## Principles

1. **License compliance is non-negotiable.** Every data source has a license. Every license has constraints. We honor them. When in doubt, we ask the source — never assume permission.
2. **Privacy is engineered, not bolted on.** Personally identifying information is minimized at ingestion, never extracted by mistake at the dashboard layer.
3. **Open by default for derived data.** Aggregates we compute are released under permissive licenses. Raw data we redistribute is released only when source licenses permit.
4. **Provenance is preserved.** Every published datum traces back to its source through documented transformations.

## Data classification

Every dataset in the project is classified into one of four categories:

| Class | Examples | Storage | Retention | Access |
|-------|----------|---------|-----------|--------|
| **Public-source** | Stack Overflow dumps, Wikipedia, OpenAlex, arXiv | S3 (versioned, encrypted at rest) | Indefinite | Anyone with bucket access (engineering team) |
| **Public-derived** | Our monthly panels, capability indices, estimates | S3 + PostgreSQL | Indefinite | Public via API |
| **Restricted-source** | UpToDate edits (if licensed), Lexis citations (if licensed) | S3 (separate restricted bucket, additional KMS key) | Per license terms | Named individuals only |
| **PII / sensitive** | Expert survey responses (with names), email addresses | PostgreSQL (encrypted), separate database | Minimum required for analysis (~5 years) | PI + project admin only |

Each dataset's classification is documented in `docs/data_sources/<source>.md`.

## License compliance

For each public source, we maintain a `LICENSE_COMPLIANCE.md` in its data-sources doc. It documents:

- The license text or link.
- Specific obligations (attribution, share-alike, redistribution rules, modification rules).
- How we honor each obligation.
- Date of last review.

### Stack Exchange (CC BY-SA 4.0)

- **Attribution:** every page citing Stack Exchange data includes a link to the original site and the data dump.
- **Share-alike:** our derived data inheriting from CC BY-SA is itself published under CC BY-SA.
- **No redistribution of raw dumps:** we don't republish the bulk archives. We publish only our aggregates.

### GitHub Archive (project-specific)

- BigQuery public dataset, accessible to anyone with a Google Cloud account.
- We extract aggregates only. Raw events are not redistributed.

### Wikipedia / Wikimedia (CC BY-SA 4.0 or GFDL)

- Same model as Stack Exchange. Attribution + share-alike on derived data.
- We don't redistribute full dumps; we link to Wikimedia's official mirrors.

### OpenAlex (CC0)

- Most permissive. We can redistribute as we wish.

### arXiv (varies; metadata under CC0, content varies)

- We use only metadata (titles, abstracts, dates), which is CC0.
- We never republish full text without explicit permission.

### PubMed (US government work, public domain)

- Permissive. Document retrieval may have publisher restrictions; we use only metadata.

### CourtListener (varies; mostly public-domain government works)

- Document and brief metadata is public domain.
- We use only metadata; we don't redistribute filings.

### Reddit (Reddit ToS)

- Sensitive area. Reddit's ToS for academic use evolved post-2023. We use:
  - Pushshift archives ingested before the ToS change for historical analysis (allowed under the academic-use exception in their archive program).
  - Forward-looking data via the academic API where available.
- We never publish identifiable user content. Aggregates only.

### HELM benchmarks (varies, mostly Apache 2.0 or CC BY 4.0)

- Permissive. We attribute Stanford CRFM in any derived publication.

If a license question arises that this document doesn't answer: stop, ask, document the resolution here.

## Privacy

### What we never collect

- **End-user PII via the dashboard.** No accounts. No login. No tracking pixels. Plausible/Umami analytics only — they hash and discard IP addresses.
- **Source-individual PII at scale.** When ingesting Stack Overflow or Wikipedia, individual usernames are aggregated immediately. They are never propagated past the staging layer.
- **Reddit user content.** We extract only counts and aggregates, not text or usernames.

### What we do collect, with care

**Expert survey responses** include names and email addresses (for payment and follow-up). Stored encrypted in a separate database. Retention: 5 years post-completion of the project. Subjects can request deletion at any time per `docs/policy/data-deletion.md`.

**Press contact information** for outreach in phase 5. Voluntary, single-purpose, deleted after the relevant outreach campaign.

### Data access logging

All access to PII / sensitive data is logged via PostgreSQL row-level access logs. Quarterly audit by PI.

### Right of deletion

Anyone can request deletion of their personal data via `privacy@knowledge-elasticity.org`. Requests acknowledged within 7 days, completed within 30 days unless legal hold applies (none currently).

## Public data releases

We publish three flavors of derived data:

### Monthly snapshots

Posted to Zenodo with a DOI on the first business day of each month. Format:
- A `.tar.gz` containing parquet files for each mart.
- A `manifest.json` with content hashes and schema versions.
- A `LICENSE.md` per the source-license analysis.
- A `CITATION.cff` so academic users can cite the dataset.

### Reproduction bundles

Per estimate, as described in `11_MODULE_ESTIMATION.md`. Posted to Zenodo with the corresponding paper.

### Real-time API

`/api/v1/...` endpoints serve current state. Always paired with a published snapshot for citability.

## Schemas and versioning

All schemas live in `transform/models/marts/_<n>__models.yml` (dbt) and `analytics/<n>/schemas.py` (Python).

### Versioning rules

- **Backward-compatible additions** (new columns, new optional fields): minor version bump (1.2 → 1.3).
- **Deprecation** (column will be removed): announced with 6-month notice, doc'd in CHANGELOG, deprecation header in API responses.
- **Breaking changes** (column type change, semantic change): major version bump (1.x → 2.0). Both versions live concurrently for 6 months.

### Schema evolution

Every change has:
- A migration in dbt.
- An entry in `CHANGELOG.md`.
- Communication on the status page if customer-visible.
- Updated example queries in `docs/data/examples.md`.

## Data retention

| Class | Default retention | Justification |
|-------|-------------------|---------------|
| Raw archives (S3) | Indefinite | Reproducibility |
| Derived marts | Indefinite | Reproducibility |
| Application logs | 30 days dev / 90 staging / 180 prod | Operational; cost |
| API access logs | 30 days | Privacy minimization |
| Expert survey responses | 5 years post-project | Reanalysis if needed |
| Email addresses (press) | Until campaign complete | Single purpose |

## Provenance

Every published number traces back through:

1. **Effort proxy** → which dbt model produced it, which staging models fed it, which raw ingestion produced those.
2. **Capability index** → which benchmarks contributed, which adoption indicator, which expert assessment quarter.
3. **Estimate** → which input data version, which code SHA, which config.

The `/api/v1/estimates/{id}/provenance` endpoint returns the full chain. The dashboard's reproduction-info section makes this visible to users.

## Audit

Annual data audit by PI:

- Verify license compliance for each source.
- Verify data-handling agreements with experts are current.
- Verify public-data downloads are accessible and uncorrupted.
- Spot-check provenance traces on three random estimates.

Document the audit in `docs/policy/audit-<year>.md`.

## When in doubt

Ask. Document the resolution. Add to this file.

The cost of asking the wrong question is nothing. The cost of redistributing data without permission, leaking PII, or publishing an estimate that can't be reproduced, is the project's credibility.
