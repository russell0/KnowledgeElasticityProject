# PROMPT 03 — Phase 1: Foundation (Months 1–3)

## Context to load before starting

- `00_CLAUDE.md` (the operating manual)
- `01_DESIGN_SYSTEM.md` (skim — you'll need it later but not yet)
- `02_PRE_REGISTRATION.md` (read in full)

## Your goal in this phase

Stand up the skeleton of the entire KEO project: monorepo, infrastructure, the first ingestion adapter, the first dbt models, a no-op API and frontend that proves wiring works end-to-end, and full CI/CD. By the end of phase 1, every system in the architecture exists in trivial form and is wired together. No analysis happens yet.

Phase 1 success means: a developer can clone the repo, run `make dev`, and have a working end-to-end stack with sample data flowing from S3 → DuckDB → API → frontend.

## What you build in phase 1, in order

### 1.1 Monorepo skeleton

Create the directory structure exactly as specified in `00_CLAUDE.md`. Every top-level directory has a README that:
- States the directory's purpose in one sentence.
- Lists conventions specific to that directory.
- Links to the relevant phase prompt that builds it out.

Initialize:
- `pyproject.toml` at repo root using **uv** as the package manager. Workspaces for `ingestion/`, `analytics/`, `api/`. Common dev dependencies (ruff, mypy, pytest, pytest-cov) at root.
- `package.json` at repo root with workspaces for `frontend/`. Use **pnpm**.
- Top-level `Makefile` with stub targets: `dev`, `test`, `lint`, `format`, `reproduce`, `clean`, `infra-plan`, `infra-apply`. Stubs print a phase-appropriate "not yet implemented" message except where noted below.
- `docker-compose.yml` for local dev: PostgreSQL 16, MinIO (S3-compatible), Prefect server, Grafana.
- `.editorconfig`, `.gitignore`, `.gitattributes` (with LFS hooks for any binary fixtures).
- `.env.example` with all environment variables documented but no real values.
- Pre-commit hooks: ruff, ruff-format, prettier, mypy on changed Python, eslint on changed TS, dbt parse, terraform fmt, gitleaks.

### 1.2 Infrastructure as code (Terraform)

In `infra/`, create three environment stacks (`dev`, `staging`, `prod`) that share modules from `infra/modules/`. Modules to create in this phase:

- `network`: VPC, subnets, NAT, security groups.
- `data`: RDS PostgreSQL 16, S3 buckets (raw, derived, artifacts, logs — versioned + encrypted), KMS key.
- `compute`: ECS cluster, task definitions for Prefect agents and the FastAPI service.
- `dns`: Route53 hosted zone for knowledge-elasticity.org with placeholder records.
- `observability`: CloudWatch log groups, Grafana Cloud workspace integration.
- `ci`: GitHub OIDC role for deployments, no long-lived credentials.

The `dev` and `staging` environments use minimal sizing (db.t4g.small, single-AZ). `prod` uses the sizing from the proposal cost model. `prod` is gated: `terraform apply` in `prod` requires manual approval via a CI environment protection rule.

State backend: S3 with DynamoDB lock table. Bootstrap this with a small `infra/bootstrap/` Terraform that creates the state bucket and lock table. Document the bootstrap procedure in `infra/README.md`.

### 1.3 Local dev environment

`make dev` should bring up:
- PostgreSQL on `localhost:5432` with seeded schema.
- MinIO on `localhost:9000` with buckets matching production names but prefixed `local-`.
- Prefect server on `localhost:4200`.
- Grafana on `localhost:3001` with pre-loaded dashboards (importable JSON in `infra/grafana-dashboards/`).
- The FastAPI service on `localhost:8000`.
- The Next.js frontend on `localhost:3000`.

A developer cloning the repo and running `make dev` for the first time on a clean machine should get a working stack within 5 minutes, assuming Docker is installed.

### 1.4 First ingestion adapter: Stack Exchange

Stack Exchange is the simplest source (quarterly bulk dump on Internet Archive, well-documented schema, generous license). Build it first as the reference implementation that other adapters will follow.

Build in `ingestion/adapters/stack_exchange/`:
- `client.py`: a thin wrapper around urllib/requests for fetching dumps, with checksum verification, resumable downloads, and rate-limit-aware retries (use `tenacity`).
- `parser.py`: stream-parses the 7zip archives without decompressing to disk. Use `py7zr` + `lxml.etree.iterparse`. Produces structured records.
- `schemas.py`: Pydantic v2 models for each entity (Post, User, Comment, Vote, Tag).
- `pipeline.py`: a Prefect flow that orchestrates fetch → parse → archive-to-S3 → load-to-staging.
- `tests/`: 
  - Unit tests with VCR cassettes for the HTTP layer.
  - Integration tests against a tiny fixture archive (1MB synthetic data).
  - Property-based tests via Hypothesis for the parser.
- `README.md`: explains the source, schema, license, and how to run.

The adapter must be **idempotent**. Re-running on the same input produces the same output. Use content-addressed file naming in S3.

### 1.5 First dbt models

In `transform/`, set up a working dbt project with DuckDB adapter:

- `dbt_project.yml`: standard config. 
- `profiles.yml`: profiles for local DuckDB and remote PostgreSQL targets.
- `models/staging/stack_exchange/`: staging models for the entities ingested above. One model per entity. Each declares column types, tests for unique/not_null on primary keys, and source freshness expectations.
- `models/intermediate/`: empty for now, with a README placeholder.
- `models/marts/`: a single placeholder mart `_dim_domain` that hardcodes the eight domain IDs as seed data.
- `seeds/domains.csv`: the eight rows of domain metadata (ID, name, description, primary effort proxy field name, etc.).

dbt tests must pass on every commit via CI.

### 1.6 No-op API

In `api/`, build a FastAPI service that exposes:
- `GET /healthz` — liveness probe.
- `GET /readyz` — readiness probe (verifies DB connection).
- `GET /api/v1/domains` — returns the eight domains from the dim_domain mart.
- `GET /api/v1/domains/{domain_id}` — returns details for one domain (404 if invalid).
- `GET /api/v1/version` — returns commit SHA, build date, environment.

That's it. No estimation endpoints yet. Pydantic v2 response models. OpenAPI spec served at `/docs`. Authenticated routes (none yet, but the auth middleware exists and is wired).

### 1.7 No-op frontend

In `frontend/`, scaffold a Next.js 15 App Router project. Build:
- The default layout with the design tokens from `01_DESIGN_SYSTEM.md` wired in (colors, fonts, spacing scale).
- `/` — landing page with placeholder hero text, no charts. Just "Coming soon. The Knowledge Elasticity Observatory will measure how AI changes human learning across eight knowledge domains."
- `/domains` — lists the eight domains by fetching from the API.
- `/domains/[domain_id]` — placeholder domain page.
- Layout shell (header, footer) following the page-level layout specs.

Tailwind CSS configured with the design tokens. IBM Plex fonts self-hosted in `/public/fonts/`. No external font CDN.

The frontend deploys to a static export served by CloudFront with the API on a separate ALB. Both behind the same Route53 hosted zone.

### 1.8 CI/CD

`.github/workflows/`:
- `ci.yml` — on every push: lint, typecheck, tests for all changed packages. Coverage uploaded to Codecov. Block merge if coverage drops below threshold.
- `deploy-staging.yml` — on merge to `main`: build Docker images, push to ECR, deploy to staging via Terraform, run smoke tests.
- `deploy-prod.yml` — on tag `v*`: same as staging but to prod, gated by manual approval.
- `nightly.yml` — runs ingestion smoke tests, dbt parse and test, infrastructure drift detection.

All deploys use OIDC. No long-lived AWS credentials in GitHub Actions.

### 1.9 Observability scaffolding

Pre-built Grafana dashboards in `infra/grafana-dashboards/`:
- `pipeline-health.json` — Prefect flow run metrics.
- `data-quality.json` — dbt test pass rate, source freshness, row counts.
- `api-performance.json` — request rate, latency, error rate.
- `cost-tracking.json` — daily AWS spend by service.

Sentry integrated in API and frontend. Errors above WARN level page on-call; a runbook for each error type lives in `docs/runbooks/`.

### 1.10 Documentation

In `docs/`:
- `methodology/identification.md` — placeholder structure mirroring PRE_REGISTRATION.md. Filled out in phase 2.
- `data_sources/stack_exchange.md` — full source documentation: license, schema, our extraction logic, known issues.
- `decisions/0001-monorepo-with-uv-and-pnpm.md` — first ADR documenting the package manager choice.
- `decisions/0002-no-microservices.md` — ADR documenting the monolith-first decision.
- `runbooks/ingest-stack-exchange.md` — operational runbook for re-running this ingester.

## Success criteria for phase 1

- [ ] A new contributor can run `make dev` and have a working stack in < 5 min.
- [ ] `make test` passes locally and in CI on a clean checkout.
- [ ] `make infra-plan ENV=dev` produces a clean plan.
- [ ] Stack Exchange ingester runs end-to-end on the local stack against a 1MB fixture in < 30 sec.
- [ ] dbt models compile, tests pass, lineage graph renders.
- [ ] The `/domains` API endpoint returns 8 rows.
- [ ] The frontend at `/` renders without console errors and matches the design system.
- [ ] Sentry, Grafana, and CloudWatch are receiving signals from the running staging environment.
- [ ] At least one PR has been merged through the full CI/CD pipeline including a successful staging deploy.

## What NOT to do in phase 1

- Don't implement other ingestion adapters. They come in phase 2.
- Don't implement any estimation logic. Pre-registration isn't signed yet.
- Don't fetch real Stack Exchange data at scale. Use the fixture.
- Don't deploy to prod. Staging only.
- Don't optimize anything. Make it work, then make it right, in that order.
- Don't add features beyond this scope. Discipline at the foundation pays compound interest.

## Hand-off

When phase 1 is complete, file an issue titled `[PHASE-1-COMPLETE] Foundation milestone` listing:
- Repo URL and tag.
- All success criteria with evidence (links to passing CI runs, screenshots).
- Any known limitations or follow-ups.
- An estimate of remaining ambiguity for phase 2 to address.

Then stop. Phase 2 begins after PI sign-off on this issue.
