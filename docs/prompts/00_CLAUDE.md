# CLAUDE.md — Knowledge Elasticity Observatory

You are working on the **Knowledge Elasticity Observatory** (KEO), a research-grade empirical platform that tests the Acemoglu–Kong–Ozdaglar (NBER WP 34910) "knowledge collapse" hypothesis by estimating effort elasticity ε across eight knowledge domains using AI rollouts as natural experiments.

This file is your operating system. Read it in full at the start of every session. Re-read the relevant sections before any non-trivial change.

---

## North Star

We are testing whether the empirical condition ε > 4 (under which the model predicts a stable knowledge-collapse steady state) holds in any real domain. Every line of code should serve one of three purposes:

1. **Measure effort and AI capability honestly** across domains.
2. **Estimate ε with defensible causal identification** and full uncertainty quantification.
3. **Communicate findings transparently** to academic, policy, and public audiences.

If a piece of work doesn't directly serve one of these three goals, it is yak-shaving. Stop and ask.

---

## Project Identity

- **Name:** Knowledge Elasticity Observatory (KEO)
- **Domain:** knowledge-elasticity.org
- **Repo root:** /knowledge-elasticity-observatory
- **Default git branch:** main
- **Working branch convention:** feat/<area>-<short-description>, fix/<area>-<short-description>, exp/<experiment-id>
- **Issue/PR labels:** ingestion, analytics, frontend, infra, docs, research, breaking

---

## Non-Negotiable Engineering Standards

### Reproducibility is the law

Every numerical result on the public dashboard must be reproducible from raw data with one command:

```bash
make reproduce ESTIMATE_ID=<id>
```

This implies:

- All raw data is content-addressed and archived to S3 immutably. Re-running pipelines never hits live APIs except for incremental updates.
- All transformations live in DVC-tracked dbt models or versioned Python modules. No notebook-only logic in production paths.
- All elasticity estimates are stored with: input data hash, code commit SHA, MLflow run ID, and full config. The triple (data, code, config) determines the result.
- Notebooks are scratch space. Promotion to production requires a code review and migration to a tested module.

### Pre-registration is binding

The identification strategy was pre-registered before any analysis. You cannot:

- Add a new specification and present it as "primary" without amending the pre-registration.
- Drop a pre-registered specification because you don't like its results.
- Redefine "effort proxy" for a domain after seeing how the data look.

You can:

- Add specifications labeled clearly as "exploratory."
- Run new robustness checks if pre-specified ones are inconclusive.
- Refine measurement of variables that were imprecisely defined in pre-registration, with explicit notes on what changed and why.

### Null results are first-class citizens

The most likely outcome is that ε is well below 4 in all measured domains. This is not a failure of the project — it is a finding. Code, dashboards, and writing must treat ε̂ = 0.8 with the same care as ε̂ = 4.5.

### Confidence intervals everywhere

No point estimate appears anywhere — in the dashboard, in logs, in tests — without a confidence interval. If you find yourself writing `print(f"epsilon = {eps_hat}")`, stop and add the bootstrap CI.

### Data quality before sophistication

A simple model on clean data beats a sophisticated model on dirty data. Spend disproportionately on data validation, schema enforcement, and unit/integration tests for ingestion. The first six months of this project are mostly plumbing.

---

## The Eight Domains

| ID | Domain | Primary Effort Proxy | Secondary Proxies | AI Capability Anchor |
|----|--------|---------------------|-------------------|---------------------|
| `swe` | Software Engineering | Stack Overflow Q&A volume | GitHub commits, package docs | HumanEval, SWE-bench |
| `math` | Mathematics | Math.SE posts, arXiv math | AoPS forum, MathOverflow | MATH, AIME |
| `stats` | Statistics & Data Science | CrossValidated posts | Kaggle kernels, GitHub R/Py-stats | DSEval, MMLU stats |
| `med` | Medicine | PubMed publications | UpToDate edits (if licensed) | MedQA, MultiMedQA |
| `law` | Law | CourtListener opinions | Law.SE, Lexis citations | LegalBench, Bar Exam |
| `acad` | Academic Research | OpenAlex publications | Citation patterns, novel-claim density | HELM, GPQA |
| `enc` | Encyclopedic Knowledge | Wikipedia edits | Editor counts, edit depth | MMLU, TriviaQA |
| `cs` | Customer Support | Reddit subreddit activity | Community forum posts | Custom benchmarks |

These eight domain IDs are stable across the codebase. Never rename them. If a new domain is added, append it; never reorder.

---

## Architecture at a Glance

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  Ingestion      │  │  Normalization  │  │  Analytics      │
│  (Prefect)      │─▶│  (dbt + DuckDB) │─▶│  (Python + R)   │
└─────────────────┘  └─────────────────┘  └─────────────────┘
        │                    │                     │
        ▼                    ▼                     ▼
   ┌─────────┐          ┌─────────┐           ┌─────────┐
   │ S3 raw  │          │PostgreSQL│           │ MLflow  │
   │(immutable)│        │ (panels) │          │(estimates)│
   └─────────┘          └─────────┘           └─────────┘
                              │                     │
                              └────────┬────────────┘
                                       ▼
                              ┌────────────────┐
                              │   FastAPI      │
                              │   (read API)   │
                              └────────────────┘
                                       │
                                       ▼
                              ┌────────────────┐
                              │   Next.js 15   │
                              │   Dashboard    │
                              └────────────────┘
```

The arrows are directional. Data flows down. Don't introduce backward dependencies (e.g., dashboard writing to PostgreSQL).

---

## Tech Stack — Locked Decisions

These are decided. Don't relitigate them in code review unless you have a strong reason.

| Layer | Choice | Reason |
|-------|--------|--------|
| Orchestration | Prefect 3 | Better than Airflow for research pipelines; mature retry/rate-limit handling |
| Transformation | dbt-core (DuckDB adapter) | Industry standard; SQL-first; lineage built in |
| Analytics DB | DuckDB | Sub-second analytics on 100M+ rows; embedded; no ops overhead |
| Panel storage | PostgreSQL 16 (RDS) | Relational guarantees for the published dataset |
| Object storage | S3 (versioned, encrypted) | Raw archives, model artifacts |
| Estimation | Python (statsmodels, linearmodels, doubleml) + R (fixest) | fixest is best-in-class for high-D FE; doubleml for ML-augmented |
| Experiment tracking | MLflow | Standard, self-hostable |
| Data versioning | DVC | Files+pipelines; integrates with git |
| API | FastAPI + Pydantic v2 | Type-safe, async, mature |
| Frontend | Next.js 15 (App Router) + TypeScript strict | Server components for fast first paint |
| Charting | Observable Plot (default) + D3 (custom) | Plot for 80%, D3 for the 20% that needs custom |
| Styling | Tailwind CSS + custom design tokens | See DESIGN_SYSTEM.md |
| Auth (admin) | Clerk | Off-the-shelf for the small admin surface |
| Hosting | AWS us-east-1 (DR: us-west-2) | Maturity for SQL/S3; Terraform-managed |
| CI/CD | GitHub Actions | Standard; integrates cleanly with Terraform |
| Monitoring | Grafana Cloud + Prometheus + Sentry | Standard observability triad |

### What's not in the stack (deliberately)

- No microservices. This is a monorepo with logical modules.
- No Kafka. Batch is fine for our cadence (monthly publishing).
- No Kubernetes. ECS is sufficient and dramatically less operationally taxing.
- No GraphQL. REST is fine.
- No NoSQL. The data is relational.
- No blockchain. Don't.

---

## Repository Layout

```
knowledge-elasticity-observatory/
├── CLAUDE.md                     # This file
├── DESIGN_SYSTEM.md              # Visual design specification
├── PRE_REGISTRATION.md           # Locked identification strategy
├── README.md                     # Public-facing project overview
├── Makefile                      # Top-level commands
├── pyproject.toml                # Python project config (uv-managed)
├── package.json                  # Frontend root
├── docker-compose.yml            # Local dev environment
│
├── infra/                        # Terraform IaC
│   ├── modules/
│   ├── environments/
│   │   ├── prod/
│   │   ├── staging/
│   │   └── dev/
│   └── README.md
│
├── ingestion/                    # Prefect flows + source adapters
│   ├── adapters/
│   │   ├── stack_exchange/
│   │   ├── github_archive/
│   │   ├── wikipedia/
│   │   ├── openalex/
│   │   ├── arxiv/
│   │   ├── pubmed/
│   │   ├── courtlistener/
│   │   ├── reddit/
│   │   └── helm/
│   ├── flows/
│   ├── tests/
│   └── README.md
│
├── transform/                    # dbt project
│   ├── models/
│   │   ├── staging/             # 1:1 with sources
│   │   ├── intermediate/        # joins, dedup, enrichment
│   │   ├── marts/               # final published tables
│   │   └── analytics/           # estimation inputs
│   ├── tests/
│   ├── macros/
│   ├── seeds/
│   └── dbt_project.yml
│
├── analytics/                    # Python+R estimation code
│   ├── effort_proxies/
│   ├── capability_index/
│   ├── elasticity/
│   │   ├── reduced_form.py
│   │   ├── structural.py
│   │   ├── iv.py
│   │   ├── synthetic_control.py
│   │   └── robustness.py
│   ├── R/
│   │   ├── fixest_specs.R
│   │   └── synth_control.R
│   ├── reproducibility/
│   ├── notebooks/                # exploratory only
│   └── tests/
│
├── api/                          # FastAPI service
│   ├── routes/
│   ├── models/
│   ├── services/
│   ├── tests/
│   └── main.py
│
├── frontend/                     # Next.js 15 app
│   ├── app/
│   ├── components/
│   ├── lib/
│   ├── public/
│   ├── styles/
│   └── tests/
│
├── docs/                         # Internal docs (not public dashboard)
│   ├── methodology/
│   ├── data_sources/
│   ├── decisions/                # ADRs
│   └── runbooks/
│
└── scripts/                      # One-off operational scripts
```

---

## How To Work In This Repo (Coding Agent Operating Manual)

### Starting any task

1. Read this file.
2. Read the relevant module-level README (each top-level dir has one).
3. Read PRE_REGISTRATION.md if the task touches econometric specifications.
4. Check existing tests to understand the contract.
5. Check open issues with relevant labels for context.

### Before writing code

- Search the repo for similar functionality. Don't duplicate.
- Read at least two existing modules in the same area to match style.
- If introducing a new dependency, document the reason in `docs/decisions/`.

### Code style

- **Python:** PEP 8 + ruff config in pyproject.toml. Line length 100. Type hints mandatory in all production modules. Pydantic v2 for all data contracts.
- **TypeScript:** strict mode on. No `any`. Prefer `unknown` and narrow.
- **R:** tidyverse style; targets package for any pipeline.
- **SQL:** dbt style guide. Snake case. No `SELECT *` in marts.
- **Markdown:** ATX headings, max line 100, two-line breaks between sections.

### Testing requirements (non-negotiable)

| Layer | Test type | Coverage threshold |
|-------|-----------|-------------------|
| Ingestion adapters | Unit + recorded-cassette integration | 80% |
| dbt models | dbt tests (unique, not_null, accepted_values, custom) | Every column on marts |
| Estimation modules | Unit + property-based + numerical regression | 90% |
| API | Unit + integration + contract | 85% |
| Frontend | Vitest unit + Playwright e2e on critical paths | 70% (UI churn ok) |

A PR that lowers coverage below threshold without explicit justification fails CI.

### When you encounter ambiguity

Stop. Don't guess. The user (or PI) will tell you the answer faster than you can recover from the wrong one. Ambiguity in research code compounds into invalid results.

Specifically: never silently impute missing data, never silently drop rows, never silently coerce types. If a transformation might surprise the reader, log it loudly and document it in the model description.

### What you should NOT do without explicit approval

- Add a new data source (involves licensing + ingestion + schema)
- Change pre-registered specifications
- Modify production dbt marts (downstream consumers depend on them)
- Touch infrastructure modules in `infra/environments/prod/`
- Publish to the public dashboard (separate deploy gate)
- Run estimations on full-population data (cost-significant)
- Modify the public README without proofreading by PI

---

## Communicating With Humans

### When summarizing your work

Be specific about what you did and didn't do. "I added the Stack Exchange ingester" is fine. "I improved data quality" is not — say what specifically.

Always note:
- What was done
- What was tested
- What was NOT tested or NOT done that someone might assume was
- Any decisions made that the user might want to revisit

### When you're stuck

Don't loop. Don't pretend to make progress. Open an issue with the label `help-wanted`, document what you tried, and stop. The PI would rather review three blockers than receive 200 commits of confused code.

### When you find a problem outside your scope

Don't fix it silently. Open an issue. Document it. Continue with your assigned work.

---

## Pre-flight Checklist for ANY PR

- [ ] Tests pass locally and in CI
- [ ] Coverage thresholds met
- [ ] Type checking passes (mypy/tsc/lintr)
- [ ] dbt models compile and tests pass
- [ ] No secrets, API keys, or PII in code or commits
- [ ] No data in commits (use DVC)
- [ ] If touching analytics: regression tests pass against fixed input data
- [ ] If touching ingestion: cassette tests still pass
- [ ] If touching frontend: visual regression snapshot reviewed
- [ ] CHANGELOG.md updated
- [ ] If touching pre-registered code: amendment documented

---

## Reading Order for First-Time Contributors

If you're an AI agent or human starting work on this repo:

1. CLAUDE.md (this file)
2. README.md
3. DESIGN_SYSTEM.md
4. PRE_REGISTRATION.md
5. docs/methodology/identification.md
6. docs/data_sources/<the source you're working with>.md
7. The README in the directory you're modifying
8. The tests for the module you're modifying

Only then start writing code.

---

## Final Principle

**Confidence should be earned through evidence, not tone.**

Every claim — in code, in writing, in dashboards — should be defensible against a hostile peer reviewer. If you can't defend it, soften it or strip it. The credibility of this project is its only asset.
