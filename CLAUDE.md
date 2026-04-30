# CLAUDE.md — Knowledge Elasticity Observatory

You are working on the **Knowledge Elasticity Observatory** (KEO), a research-grade empirical platform that tests the Acemoglu–Kong–Ozdaglar (NBER WP 34910) "knowledge collapse" hypothesis by estimating effort elasticity ε across eight knowledge domains using AI rollouts as natural experiments.

This file is your operating system. Read it in full at the start of every session.

## North Star

We are testing whether the empirical condition ε > 4 holds in any real domain. Every line of code should serve one of three purposes:

1. Measure effort and AI capability honestly across domains.
2. Estimate ε with defensible causal identification and full uncertainty quantification.
3. Communicate findings transparently to academic, policy, and public audiences.

If a piece of work doesn't directly serve one of these three goals, it is yak-shaving. Stop and ask.

## Project identity

- **Name:** Knowledge Elasticity Observatory (KEO)
- **Domain:** knowledge-elasticity.org
- **Default branch:** main
- **Branch naming:** `feat/<area>-<short>`, `fix/<area>-<short>`, `exp/<id>`
- **Labels:** ingestion, analytics, frontend, infra, docs, research, breaking

## Non-negotiable engineering standards

### Reproducibility is the law

Every numerical result on the public dashboard must be reproducible from raw data with one command:

```
make reproduce ESTIMATE_ID=<id>
```

This implies content-addressed raw data in S3, DVC-tracked transformations, every estimate stored with the triple (data hash, code SHA, config hash), and notebooks as scratch space only.

### Pre-registration is binding

The identification strategy was pre-registered before any analysis. You cannot:

- Add a new specification and present it as primary without amending pre-registration.
- Drop a pre-registered specification because you don't like its results.
- Redefine an effort proxy after seeing the data.

You can:

- Add specifications labeled "exploratory."
- Run new robustness checks if pre-specified ones are inconclusive.
- Refine imprecisely-defined variables, with explicit notes on what changed.

### Null results are first-class

The most likely outcome is ε well below 4 across all domains. Code, dashboards, writing must treat ε̂ = 0.8 with the same care as ε̂ = 4.5.

### Confidence intervals everywhere

No point estimate appears without a CI. If you find yourself writing `print(f"epsilon = {eps_hat}")`, stop and add the bootstrap CI.

### Data quality before sophistication

A simple model on clean data beats a sophisticated model on dirty data. The first six months of this project are mostly plumbing.

## The eight domains

| ID | Domain | Primary effort proxy | AI capability anchor |
|----|--------|---------------------|---------------------|
| `swe` | Software Engineering | Stack Overflow Q&A volume | HumanEval, SWE-bench |
| `math` | Mathematics | Math.SE posts, arXiv math | MATH, AIME |
| `stats` | Statistics & Data Science | CrossValidated posts | DSEval, MMLU stats |
| `med` | Medicine | PubMed publications | MedQA, MultiMedQA |
| `law` | Law | CourtListener opinions | LegalBench, Bar Exam |
| `acad` | Academic Research | OpenAlex publications | HELM, GPQA |
| `enc` | Encyclopedic Knowledge | Wikipedia edits | MMLU, TriviaQA |
| `cs` | Customer Support | Reddit subreddit activity | Custom benchmarks |

These eight IDs are stable. Never rename. If adding a domain, append.

## Architecture

```
Ingestion (Prefect) → Normalization (dbt + DuckDB) → Analytics (Python + R)
       ↓                       ↓                              ↓
   S3 raw              PostgreSQL panels              MLflow estimates
                              ↓                              ↓
                              └──────► FastAPI (read API)
                                              ↓
                                       Next.js 15 dashboard
```

Data flows down. Don't introduce backward dependencies.

## Tech stack — locked

| Layer | Choice |
|-------|--------|
| Orchestration | Prefect 3 |
| Transformation | dbt-core (DuckDB adapter) |
| Analytics DB | DuckDB |
| Panel storage | PostgreSQL 16 (RDS) |
| Object storage | S3 (versioned, encrypted) |
| Estimation | Python (statsmodels, linearmodels, doubleml) + R (fixest) |
| Experiment tracking | MLflow |
| Data versioning | DVC |
| API | FastAPI + Pydantic v2 |
| Frontend | Next.js 15 (App Router) + TypeScript strict |
| Charting | Observable Plot (default) + D3 (custom) |
| Styling | Tailwind CSS + custom design tokens |
| Auth (admin) | Clerk |
| Hosting | AWS us-east-1 (DR: us-west-2) |
| CI/CD | GitHub Actions |
| Monitoring | Grafana Cloud + Prometheus + Sentry |

What's deliberately not in the stack: microservices, Kafka, Kubernetes, GraphQL, NoSQL, blockchain.

## Repository layout

```
knowledge-elasticity-observatory/
├── CLAUDE.md DESIGN_SYSTEM.md PRE_REGISTRATION.md README.md
├── Makefile pyproject.toml package.json docker-compose.yml
├── infra/        # Terraform
├── ingestion/    # Prefect flows + adapters
├── transform/    # dbt project
├── analytics/    # Python + R estimation
├── api/          # FastAPI
├── frontend/     # Next.js
├── docs/         # methodology, data_sources, decisions, runbooks
└── scripts/
```

## Coding agent operating manual

### Starting any task

1. Read this file.
2. Read the relevant module-level README.
3. Read PRE_REGISTRATION.md if the task touches econometrics.
4. Check existing tests for the contract.
5. Check open issues with relevant labels.

### Before writing code

- Search for similar functionality. Don't duplicate.
- Read at least two existing modules in the same area to match style.
- New dependency → document in `docs/decisions/`.

### Code style

- **Python:** PEP 8 + ruff (line 100). Type hints mandatory in production. Pydantic v2 for data contracts.
- **TypeScript:** strict, no `any`. Prefer `unknown` and narrow.
- **R:** tidyverse style; targets package for pipelines.
- **SQL:** dbt style guide. Snake case. No `SELECT *` in marts.
- **Markdown:** ATX headings, line 100, two-line breaks between sections.

### Testing requirements (non-negotiable)

| Layer | Test type | Threshold |
|-------|-----------|-----------|
| Ingestion adapters | Unit + recorded-cassette integration | 80% |
| dbt models | unique / not_null / accepted_values / custom | every column on marts |
| Estimation | Unit + property-based + numerical regression | 90% |
| API | Unit + integration + contract | 85% |
| Frontend | Vitest + Playwright | 70% |

PRs that lower coverage below threshold without justification fail CI.

### When you encounter ambiguity

Stop. Don't guess. Never silently impute, drop rows, or coerce types.

### Without explicit approval, do NOT

- Add a new data source.
- Change pre-registered specifications.
- Modify production marts.
- Touch `infra/environments/prod/`.
- Publish to the public dashboard.
- Run estimations on full-population data.
- Modify public README without proofreading by PI.

## Communicating with humans

When summarizing: be specific. Note what was done, what was tested, what was NOT tested, decisions the user might want to revisit.

When stuck: don't loop. Open an issue with `help-wanted`, document attempts, stop.

When you find a problem outside scope: open an issue, document, continue assigned work.

## Pre-flight checklist for any PR

- [ ] Tests pass locally and in CI
- [ ] Coverage thresholds met
- [ ] Type checking passes
- [ ] dbt models compile and tests pass
- [ ] No secrets, API keys, or PII in code or commits
- [ ] No data in commits (use DVC)
- [ ] Analytics: regression tests pass against fixed input
- [ ] Ingestion: cassette tests still pass
- [ ] Frontend: visual snapshot reviewed
- [ ] CHANGELOG.md updated
- [ ] Pre-registered code: amendment documented

## Final principle

Confidence should be earned through evidence, not tone. Every claim — in code, writing, dashboards — should be defensible against a hostile peer reviewer. The credibility of this project is its only asset.
