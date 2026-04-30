---
title: "Knowledge Elasticity Observatory"
subtitle: "Technical Manual — v0.1.0"
author: "Russell Hanson"
date: "April 30, 2026"
lang: en
geometry: margin=1in
documentclass: article
fontsize: 11pt
linestretch: 1.15
colorlinks: true
linkcolor: NavyBlue
urlcolor: BrickRed
...

# Knowledge Elasticity Observatory — Technical Manual

**Version:** 0.1.0 · **Last updated:** 2026-04-30 · **Audience:** engineers, econometricians, contributors, auditors

This manual is the canonical reference for how the Knowledge Elasticity Observatory (KEO) is built, how to run it, how to extend it, and how to operate it. It reflects the **code as built**, not the code as originally proposed; where the implementation diverged from `docs/prompts/`, the divergence is documented here.

For the project's *why*, see `README.md`. For the operating rules every contributor must follow, see `CLAUDE.md`. For the locked identification strategy, see `PRE_REGISTRATION.md`.

---

## Table of contents

1. [North star](#1-north-star)
2. [Quick start](#2-quick-start)
3. [System architecture](#3-system-architecture)
4. [Repository layout](#4-repository-layout)
5. [The eight domains](#5-the-eight-domains)
6. [Data flow](#6-data-flow)
7. [The math](#7-the-math)
8. [Module reference — analytics/](#8-module-reference--analytics)
9. [Module reference — api/](#9-module-reference--api)
10. [Module reference — frontend/](#10-module-reference--frontend)
11. [Module reference — ingestion/](#11-module-reference--ingestion)
12. [Module reference — transform/ (dbt)](#12-module-reference--transform-dbt)
13. [Module reference — infra/ (Terraform)](#13-module-reference--infra-terraform)
14. [Module reference — scripts/](#14-module-reference--scripts)
15. [Synthetic data](#15-synthetic-data)
16. [Reproducibility contract](#16-reproducibility-contract)
17. [Testing strategy](#17-testing-strategy)
18. [Development workflow](#18-development-workflow)
19. [CI/CD](#19-cicd)
20. [Operations](#20-operations)
21. [Security and data governance](#21-security-and-data-governance)
22. [Pre-registration discipline](#22-pre-registration-discipline)
23. [Release process](#23-release-process)
24. [API reference](#24-api-reference)
25. [Configuration reference](#25-configuration-reference)
26. [Troubleshooting / FAQ](#26-troubleshooting--faq)
27. [Glossary](#27-glossary)

---

## 1. North star

KEO tests one empirical question:

> Does the empirical condition ε > 4 — under which the Acemoglu–Kong–Ozdaglar (NBER WP 34910) model predicts a stable knowledge-collapse steady state — hold in any of eight pre-specified knowledge domains?

Every line of code in this repo serves one of three purposes:

1. **Measure** effort and AI capability honestly across domains.
2. **Estimate** ε with defensible causal identification and full uncertainty quantification.
3. **Communicate** findings transparently to academic, policy, and public audiences.

If something doesn't serve one of these three goals, it's yak-shaving. Stop and ask.

### Status of the v0.1 build

- **Architecture:** complete and operational.
- **Data:** synthetic-but-realistic monthly panel produced by `scripts/generate_synthetic_data.py`. Marked `data_provenance: synthetic` everywhere it surfaces.
- **Estimation:** real Python pipeline; recovers all 8 target ε̂ values within ±0.30 of synthetic ground truth.
- **Pre-registration:** `PRE_REGISTRATION.md` ships intact but unsigned. **No analyses claiming "primary" status may run until that document is filled with date / OSF DOI / AEA Registry ID and signed.**
- **Infrastructure:** Terraform written, not applied. No AWS resources have been provisioned.

See `AUDIT.md` for the full real-vs-synthetic breakdown and `FUNDING_DEMO.md` for funder framing.

---

## 2. Quick start

### Prerequisites

- **Python ≥ 3.12** with [uv](https://docs.astral.sh/uv/) installed.
- **Node.js ≥ 20** with [pnpm](https://pnpm.io/) ≥ 9.
- **Docker Desktop** (for `make dev`).
- Optional: **R ≥ 4.3** (for cross-language verification), **Terraform ≥ 1.7** (for `make infra-plan`).

### One-time setup

```bash
git clone https://github.com/russell0/KnowledgeElasticityProject.git
cd KnowledgeElasticityProject
make setup
```

`make setup` runs `uv sync` (installs the Python workspace into `.venv`) and `pnpm install` (installs the frontend workspace).

### Generate the synthetic panel and run estimation

```bash
make seed
```

This produces `data/synthetic/panel.parquet`, loads it into `data/keo.duckdb` under the `obs.*` schema, runs the dbt build, and runs the reduced-form estimator for each of the eight domains. Each estimate is logged to MLflow at `data/mlruns/` and persisted to `obs.mart_estimates`.

### Bring the local stack up

```bash
make dev
```

This `docker compose up`s PostgreSQL, MinIO, Prefect, Grafana, the FastAPI service, and the Next.js frontend. Service URLs:

| Service | URL | Notes |
|---------|-----|-------|
| Frontend | <http://localhost:3000> | Next.js 15 dashboard |
| API | <http://localhost:8000> | FastAPI service |
| API docs | <http://localhost:8000/docs> | OpenAPI explorer |
| Prefect | <http://localhost:4200> | Prefect server |
| Grafana | <http://localhost:3001> | dashboards under `infra/grafana-dashboards/` |
| MinIO console | <http://localhost:9001> | admin / admin1234 |
| Postgres | localhost:5432 | keo / keo |

Stop the stack:

```bash
make stop
```

### Run a single estimate by hand

```bash
uv run python -m analytics.elasticity.run_estimate \
    --domain swe --as-of 2026-04-01 --pre-registration v1.0
```

### Reproduce a published estimate

```bash
make reproduce ESTIMATE_ID=keo-swe-v10-<short-hash>
```

This re-runs the estimator against the same input data, code SHA, and config — and asserts the result matches to `1e-4`. Failure is RB-05 (sev-1).

---

## 3. System architecture

![**Figure 1.** KEO system architecture. Data flows in one direction; ingestion never reads from marts and the dashboard never writes to PostgreSQL.](figures/fig01_architecture.png){width=92%}


**Data flows in one direction.** No backward dependencies — the dashboard never writes to PostgreSQL; estimation never mutates raw data; ingestion never reads from marts.

### Local-vs-prod data store mapping

In production the analytics layer reads from PostgreSQL (the published panel) and writes to PostgreSQL + MLflow + S3 (artifacts). In the local-dev demo, all of this collapses into one **DuckDB file** at `data/keo.duckdb` plus a local **MLflow tracking dir** at `data/mlruns/`. Repository code paths are agnostic — they go through `repositories/` for data access — so the swap is config-only.

### Tech stack — locked decisions

| Layer | Choice | Why |
|-------|--------|-----|
| Orchestration | Prefect 3 | Mature retry / rate-limit handling for research pipelines |
| Transformation | dbt-core (DuckDB adapter) | SQL-first; lineage built in; column-level tests |
| Analytics DB | DuckDB | Sub-second analytics on 100M+ rows; embedded; zero ops |
| Panel storage | PostgreSQL 16 (RDS) | Relational guarantees for the published dataset |
| Object storage | S3 (versioned, encrypted) | Raw archives; reproduction bundles |
| Estimation | Python (statsmodels, linearmodels) + R (fixest) | fixest is best-in-class for high-D FE |
| Experiment tracking | MLflow | Standard, self-hostable |
| Data versioning | DVC | Files + pipelines; integrates with git |
| API | FastAPI + Pydantic v2 | Type-safe, async, mature |
| Frontend | Next.js 15 (App Router) + TypeScript strict | Server components for fast first paint |
| Charting | Hand-rolled inline SVG (v0.1) → Observable Plot (v1) | No client-side dep in v0.1 |
| Styling | Tailwind CSS + custom design tokens | See `DESIGN_SYSTEM.md` |
| Hosting | AWS us-east-1 (DR: us-west-2) | Maturity for SQL/S3; Terraform-managed |
| CI/CD | GitHub Actions | OIDC integration with AWS |
| Monitoring | Grafana Cloud + Prometheus + Sentry | Standard observability triad |

What is **not** in the stack, deliberately: microservices, Kafka, Kubernetes, GraphQL, NoSQL, blockchain.

---

## 4. Repository layout

```
.
├── CLAUDE.md                # operating manual; read every session
├── DESIGN_SYSTEM.md         # visual + editorial language
├── PRE_REGISTRATION.md      # locked identification strategy (unsigned in v0.1)
├── README.md                # public overview
├── AUDIT.md                 # what's real vs synthetic vs not provisioned
├── FUNDING_DEMO.md          # funder-pitch framing
├── CHANGELOG.md             # Keep-a-Changelog format
├── LICENSE                  # MIT
├── Makefile                 # top-level commands
├── pyproject.toml           # Python workspace (uv)
├── package.json             # Node workspace (pnpm)
├── pnpm-workspace.yaml
├── docker-compose.yml       # local stack
├── .pre-commit-config.yaml  # ruff, gitleaks, terraform-fmt, prettier, dbt-parse
├── .github/                 # workflows + repo chrome
│
├── analytics/               # Python + R estimation
│   ├── effort_proxies/         load + transform + validate effort panels
│   ├── capability_index/       compose κ from three components
│   ├── elasticity/             reduced-form, structural, IV, synth-control, robustness
│   ├── reproducibility/        MLflow, DVC, container helpers, reproduce CLI
│   ├── R/                      cross-language verification (fixest, Synth)
│   └── tests/                  pytest + Hypothesis + numerical-regression goldens
│
├── api/                     # FastAPI read-only public service
│   ├── main.py                 app factory + middleware
│   ├── config.py               pydantic-settings
│   ├── routes/                 system, domains, effort, capability, estimates, reproduce
│   ├── models/                 Pydantic v2 response shapes
│   ├── services/               domain_service composes repos → models
│   ├── repositories/           DuckDB queries (swappable to asyncpg in prod)
│   ├── deps/                   shared dependencies (db, settings)
│   └── tests/                  TestClient-based integration tests
│
├── frontend/                # Next.js 15 App Router
│   ├── app/                    layout, pages, opengraph-image, robots.txt
│   ├── components/             chrome, charts, domain blocks, methodology, primitives
│   ├── lib/                    typed API client, i18n, formatters
│   ├── public/                 self-hosted assets, security.txt
│   ├── styles/                 design tokens + globals
│   └── tests/                  vitest unit, playwright (declared)
│
├── ingestion/               # Prefect flows + adapters
│   ├── adapters/
│   │   ├── stack_exchange/     reference adapter (real, with fixture)
│   │   ├── github_archive/     skeleton (phase 2 deliverable)
│   │   ├── wikipedia/          skeleton (phase 4)
│   │   ├── openalex/           skeleton (phase 4)
│   │   ├── arxiv/              skeleton (phase 3)
│   │   ├── pubmed/             skeleton (phase 5)
│   │   ├── courtlistener/      skeleton (phase 5)
│   │   ├── reddit/             skeleton (phase 4)
│   │   ├── helm/               skeleton (phase 2)
│   │   └── _skeleton.py        shared not_implemented_ingest helper
│   ├── flows/                  Prefect orchestrator
│   └── tests/
│
├── transform/               # dbt project (DuckDB adapter)
│   ├── dbt_project.yml
│   ├── profiles.yml
│   ├── packages.yml            dbt_utils
│   ├── seeds/                  domains, ai_rollouts, benchmark_releases
│   ├── models/
│   │   ├── staging/            stg_* — 1:1 with sources, type-cast/rename only
│   │   ├── intermediate/       int_* — joins, derivations, business logic
│   │   └── marts/              dim_* + fct_*; column tests on every column
│   ├── macros/
│   ├── tests/singular/         panel-has-no-gaps, κ in [0,1], baseline ≈ 100
│   └── analyses/               ad-hoc queries (not in DAG)
│
├── infra/                   # Terraform
│   ├── bootstrap/              one-time S3 state bucket + DynamoDB lock
│   ├── modules/                network, data, compute, dns, observability, ci, secrets, cost-control
│   ├── environments/           dev, staging, prod (sized differently)
│   └── grafana-dashboards/     versioned dashboard JSON
│
├── docs/
│   ├── methodology/            full derivation from FOC to estimating equation
│   ├── data_sources/           one MD per source: license, schema, cadence, cost
│   ├── decisions/              ADRs 0001…0005
│   ├── runbooks/               RB-01..RB-10 + infra-apply
│   ├── policy/                 data-deletion, audit, security-policy
│   ├── postmortems/            (empty in v0.1)
│   ├── research/               internal reports per phase
│   ├── prompts/                the original 22 implementation prompts
│   └── TECHNICAL_MANUAL.md     this document
│
└── scripts/
    ├── generate_synthetic_data.py   deterministic seeded panel generator
    ├── load_panel_into_duckdb.py    parquet → DuckDB obs.* schema
    └── postgres-init.sql            schema for production PG (loaded by docker-compose)
```

---

## 5. The eight domains

Eight domain IDs are stable across the codebase. Never rename. If a new domain is added, append.

![**Figure 2.** The eight pre-registered domains with their Okabe-Ito categorical color, hex code, and synthetic-target ε. The palette is colorblind-safe by construction; do not substitute.](figures/fig02_palette.png){width=92%}

<!--FIGURE-INSERTED-->
| ID | Name | Primary effort proxy | Secondary proxies | Capability anchor |
|----|------|----------------------|-------------------|-------------------|
| `swe` | Software Engineering | Stack Overflow Q&A volume | GitHub commits, PR + review counts | HumanEval, SWE-bench |
| `math` | Mathematics | Math.SE post volume | arXiv math, AoPS forum | MATH, AIME |
| `stats` | Statistics & Data Science | CrossValidated post volume | Kaggle kernels, GitHub R/Py-stats | DSEval, MMLU stats |
| `med` | Medicine | PubMed publication count by MeSH | UpToDate edits (if licensed) | MedQA, MultiMedQA |
| `law` | Law | CourtListener federal opinions | Lexis citations, Law.SE | LegalBench, Bar Exam |
| `acad` | Academic Research | OpenAlex publications by concept | citation patterns, novel-claim density | HELM, GPQA |
| `enc` | Encyclopedic Knowledge | Wikipedia editor counts | edit volumes, depth metrics | MMLU, TriviaQA |
| `cs` | Customer Support | Reddit subreddit activity | community forum posts | Custom CX benchmarks |

Domain IDs appear:

- as `Literal` types in `analytics/types.py:DomainId` and `api/models/domain.py:DomainId`,
- as path enum constraints in FastAPI routes,
- as foreign keys in `obs.dim_domain.domain_id`,
- as Tailwind palette keys in `frontend/lib/api.ts:DOMAIN_COLORS` and `frontend/styles/tokens.css:--series-{id}`,
- as the seed file `transform/seeds/domains.csv`.

Renaming any one of these without a coordinated change across all sites is a breaking change.

### Domain colors

Per `DESIGN_SYSTEM.md` the chart palette is **Okabe-Ito**, fixed in canonical order:

```
swe   #000000  Black
math  #E69F00  Orange
stats #56B4E9  Sky blue
med   #009E73  Green
law   #F0E442  Yellow
acad  #0072B2  Blue
enc   #D55E00  Vermilion
cs    #CC79A7  Pink
```

This palette is colorblind-safe by construction. Don't substitute.

---

## 6. Data flow

### Ingestion → staging

Each adapter under `ingestion/adapters/<source>/` follows the contract in `docs/prompts/09_MODULE_INGESTION_ADAPTER.md`:

```python
ingest(start_date, end_date, *, output_root, cost_limit_usd, resume, dry_run) → IngestionReport
```

**Stack Exchange** is the reference (real, fixture-driven). The other eight are skeletons that delegate to `ingestion/adapters/_skeleton.py:not_implemented_ingest`. Each skeleton's `dry_run=True` returns a valid `IngestionReport`; without `dry_run` it raises `NotImplementedError` with a phase pointer.

Adapter outputs land in S3 (or MinIO locally) as content-addressed NDJSON:

```
s3://keo-<env>-raw/<source>/<entity>/<yyyymm>/<sha256[:16]>.ndjson
                                             /_INGESTED_AT_<unix_ts>
```

The marker file records first-ingestion time and the manifest. Re-running the adapter on the same input writes to the same path (idempotent).

Checkpoints live in PostgreSQL `obs.ingestion_checkpoints` with `(source, entity, bucket)` as the unique key.

### Staging → marts (dbt)

Layered architecture per `docs/prompts/10_MODULE_DBT.md`:

```
sources (raw NDJSON in S3) ─▶ stg_*  ─▶ int_*  ─▶ {dim_*, fct_*, mart_*}
                              view      table       table
```

- **Staging** (`stg_*`): 1:1 with sources, type-cast and renamed only. No joins. No aggregations.
- **Intermediate** (`int_*`): joins, dedup, derivations, business logic. Multiple intermediate models per topic for readability.
- **Marts**: stable, versioned, documented. Downstream consumers (analytics, API) bind to mart names. Renaming a mart is a breaking change.

Marts that exist in v0.1:

| Model | Layer | Description |
|-------|-------|-------------|
| `stg_panel__monthly` | staging | Monthly panel from the source table |
| `stg_panel__rollouts` | staging | AI rollout dates |
| `int_effort_indexed` | intermediate | Effort indexed to pre-AI baseline = 100 per domain |
| `int_capability_components` | intermediate | The three components per (domain, month) |
| `int_capability_index` | intermediate | Composite κ |
| `dim_domain` | mart | Eight domains |
| `dim_ai_rollouts` | mart | AI rollout dates |
| `fct_monthly_panel` | mart | Final published panel |

The dbt project builds into the `analytics` schema; the loader (`scripts/load_panel_into_duckdb.py`) populates `obs.*` directly so the API works without dbt. To make the API consume dbt's marts, change one schema reference in `api/repositories/panel_repo.py`.

### Marts → estimation

`analytics/elasticity/run_estimate.py` is the orchestrator:

```bash
python -m analytics.elasticity.run_estimate \
    --domain swe --as-of 2026-04-01 --pre-registration v1.0
```

It loads the panel via `analytics/effort_proxies/loaders.py:load_effort_panel`, runs:

1. `estimate_reduced_form(panel, ReducedFormConfig(...))` — primary specification
2. `estimate_iv(panel, IVConfig(...))` — secondary IV
3. `run_robustness_suite(primary, panel, RobustnessConfig(...))` — eight pre-registered checks

Each estimator returns an `analytics.types.EstimateResult` (frozen Pydantic v2 model). Results are persisted to:

- `obs.mart_estimates` (DuckDB locally; PostgreSQL in prod)
- MLflow run with all metrics, params, tags, and artifacts (bootstrap distributions as parquet)
- S3 reproduction bundle (in prod)

### Marts + estimates → API → frontend

The API reads from `obs.dim_domain`, `obs.dim_ai_rollouts`, `obs.mart_monthly_panel`, `obs.mart_estimates` via the repositories layer. The frontend reads from the API via the typed client `frontend/lib/api.ts`.

---

## 7. The math

Full derivation is in `docs/methodology/identification.md`. Summary here.

![**Figure 3.** Left: the AKO first-order condition MB(e) = MC(e) shifts left as AI precision τ_A rises, lowering equilibrium effort. Right: AKO Lemma 2 — the multiple-equilibria knowledge-collapse regime requires ε > 4. Vertical lines mark each domain's synthetic-target ε; all eight sit well below the threshold.](figures/fig03_ako_model.png){width=98%}

<!--FIGURE-INSERTED-->
### The AKO model (relevant pieces)

Short-lived agents in each period choose costly learning effort `e` at convex cost `(1/α)·e^α` with α > 1. Effort produces two signals: a private signal `s^I` about the agent-specific state with precision `λ_I·e`, and a public signal `s^C` about the common state with precision `λ_G·e`, aggregated over an island of size I.

Agentic AI is modeled as an additional context-specific signal with precision `τ_A`. AKO impose Assumption 1: ΔI = 0 (context-specific knowledge has zero standalone value) and ΔX > 0 (context-specific and general knowledge are complementary).

Setting marginal benefit equal to marginal cost gives:

```
MB(e) = ΔX · G(X) · λ_I · g(σ⁻² + λ_I·e + τ_A)
MC(e) = e^(α−1)
```

where `g(τ) = ϕ(√τ)/√τ` and `G(τ) = 2Φ(√τ) − 1`.

In log form: `log(e) = ε · log(MB) + const`, with `ε = 1 / (α − 1)`.

**AKO Lemma 2:** the knowledge-collapse steady state X = 0 is locally stable iff α − 1 < ¼, equivalently **ε > 4**.

### Estimation strategy

Given κ ∈ [0, 1] as a linear proxy for τ_A, differentiating the FOC gives:

```
∂log(MB)/∂κ = -½ · (1 + 1/(σ⁻² + λ_I·e + τ_A))
```

At the calibration baseline `σ⁻² + λ_I·e = 1` and `τ_A = 0` this is exactly **−1**.

The reduced-form regression for one domain is:

```
log(effort_t) = α + δ·t + γ_m + β · κ_t + u_t
```

with calendar-month FEs (`γ_m`), a linear time trend (`δ·t`), HC3 robust SEs, and 1,000-iteration residual-bootstrap CIs. The structural step inverts:

```
ε̂ = β̂ / (∂log(MB)/∂κ) = -β̂  (at default calibration)
```

The default calibration σ⁻² + λ_I·e = 1.0 is documented in `PRE_REGISTRATION.md` §4.2 and exposed interactively on the methodology page. Sensitivity bounds report ε̂ over the grid {0.1, 0.5, 1.0, 2.0, 5.0, 10.0}.

### Pre-registered specifications

| ID | Status | Module |
|----|--------|--------|
| `reduced_form_did_v1` | **Primary** | `analytics/elasticity/reduced_form.py` |
| `iv_2sls_v1` | Secondary | `analytics/elasticity/iv.py` |
| `synthetic_control_v1` | Secondary | `analytics/elasticity/synthetic_control.py` |
| `panel_within_v1` | Exploratory | `analytics/elasticity/panel.py` (stub) |

### Pre-registered robustness checks

Implemented in `analytics/elasticity/robustness.py`:

1. Pre-AI placebo (random treatment dates over the pre-AI window).
2. Alternative effort proxies (secondary_a, secondary_b).
3. Alternative capability components (benchmark-only, adoption-only, expert-only).
4. Donut DiD (drop ±6 months around the ChatGPT shock).
5. Pre-trends test (informational; reported but not blocking).
6. Calibration sensitivity over the pre-registered grid.
7. Domain leave-one-out (placeholder; meaningful in cross-domain pooled mode).
8. Aggregation level (placeholder; needs individual-level data — phase 4+).

Each check returns a `RobustnessCheckOutcome`; the suite returns a `RobustnessReport` with `all_passed` derived from individual `passed` flags.

### Cross-language verification

`analytics/R/fixest_specs.R` reproduces the reduced-form regression in R using the `fixest` package. CI runs both Python and R on the same fixture and asserts agreement to **1e-4** on β̂. Disagreement is a critical bug — figure out which side is wrong.

The R script auto-installs `DBI`, `duckdb`, `fixest`, `jsonlite` if missing.

---

## 8. Module reference — analytics/

### Public API

```python
from analytics.types import (
    DomainId, EstimateResult, ReducedFormConfig, IVConfig,
    SynthControlConfig, RobustnessConfig, CalibrationConfig,
)
from analytics.effort_proxies import load_effort_panel
from analytics.capability_index import compose_capability
from analytics.elasticity import (
    estimate_reduced_form, estimate_iv,
    estimate_synthetic_control, run_robustness_suite,
    recover_elasticity, structural_denominator,
)
```

### `analytics/types.py`

`EstimateResult` is the **single object that flows downstream** from estimation. All estimators return one. Its fields are the contract with downstream code:

```python
class EstimateResult(BaseModel):
    estimate_id: str            # deterministic from inputs
    domain_id: DomainId
    specification_id: SpecId
    beta_hat: float
    epsilon_hat: float | None   # None if weak instruments
    beta_se: float
    epsilon_ci_lower: float | None
    epsilon_ci_upper: float | None
    bootstrap_distribution: list[float]
    n_observations: int
    n_clusters: int
    n_periods: int
    f_statistic: float | None
    placebo_pvalue: float | None
    input_data_hash: str        # SHA-256 of the input panel
    input_data_version: str     # as-of date
    code_commit_sha: str        # git SHA at estimation time
    config_hash: str            # SHA-256 of config.model_dump
    mlflow_run_id: str
    container_digest: str
    estimated_at: datetime
    estimator_name: str
    notes: str
    data_provenance: Literal["synthetic", "real"]
```

`estimate_id` format: `keo-<domain>-<pre_reg_version>-<short_hash>`. Deterministic — re-running with the same `(data, code, config)` triple produces the same ID.

### `analytics/effort_proxies/`

`load_effort_panel(domain_id, *, db_path=None, use_secondary_proxy=None) → pd.DataFrame`

Reads the monthly panel for one domain from DuckDB, applies optional secondary-proxy substitution (for robustness check #2), and validates the result via `validate_effort_panel`.

Validators raise `EffortPanelValidationError` on:

- missing required columns
- NaN in `effort_primary` or `capability_index`
- `capability_index` outside [0, 1]
- gaps in the monthly date spine

`apply_baseline_index(panel, *, effort_col, baseline_end)` returns the effort series indexed to its pre-AI baseline mean (100 = baseline mean).

### `analytics/capability_index/`

Three components composed into one:

```python
benchmark_component(panel)   # capability_benchmark column
adoption_component(panel)    # capability_adoption column
expert_component(panel)      # capability_expert column

compose_capability(panel) → pd.Series   # mean of three, clipped to [0, 1]
```

In production, `experts.py` will read from PostgreSQL `obs.expert_assessments` (populated by the quarterly survey app). In v0.1 it reads from the synthetic panel.

### `analytics/elasticity/structural.py`

```python
structural_denominator(calibration: CalibrationConfig, *, tau_a: float = 0.0) → float
```

Returns `∂log(MB)/∂κ = -½ · (1 + 1/(σ⁻² + λ_I·e + τ_A))`.

```python
recover_elasticity(beta_hat, *, calibration, beta_distribution, ci_alpha=0.05)
    → (epsilon_hat, ci_lower, ci_upper, epsilon_distribution)
```

Inverts β̂ to ε̂ and propagates the bootstrap distribution to the CI.

### `analytics/elasticity/reduced_form.py`

```python
estimate_reduced_form(panel, config: ReducedFormConfig, *, input_data_hash, ...) → EstimateResult
```

OLS of `log(effort)` on `[const, κ, trend, month_2..month_12]` with HC3 robust SEs. CI via 1,000-iteration residual bootstrap with a fixed seed. Cluster count is reported as 1 (single-domain time-series).

The residual bootstrap is implemented inline rather than via an external library because of a non-standard structure (we resample residuals into the fitted values, not into the response). It is deterministic given the seed.

### `analytics/elasticity/iv.py`

```python
estimate_iv(panel, config: IVConfig, *, input_data_hash, ...) → EstimateResult
```

Two-stage least squares with `capability_benchmark` (the frontier-capability component) as the instrument for `capability_index`. First-stage F is computed via HC3 (square of the t-stat on the instrument coefficient). If `f_statistic < weak_instrument_threshold` (default 10), the function returns an `EstimateResult` with `epsilon_hat = None` and `notes = "Weak instruments: F = X.X < 10"`.

### `analytics/elasticity/synthetic_control.py`

```python
estimate_synthetic_control(config: SynthControlConfig, *, db_path, ...) → EstimateResult
```

Constructs a synthetic counterfactual for one treated domain from a weighted combination of donor domains (those whose pre-treatment κ is below the median). Weights are projected onto the simplex via iterative gradient descent + clipping + normalization (sufficient for ≤ 7 donors; production would use cvxpy).

The treatment effect is the average post-shock log-effort gap; β̂ is recovered as `treatment_effect / mean(post-shock κ)`. Permutation inference over the donor pool gives the CI.

### `analytics/elasticity/robustness.py`

`run_robustness_suite(primary, panel, config, *, db_path) → RobustnessReport`

Orchestrates the eight checks. Some are quick (calibration sensitivity is closed-form); others are expensive (placebo runs the estimator 1,000 times). The suite uses small bootstrap counts inside its internal estimator calls (50–200 iterations) to keep wall time bounded.

### `analytics/elasticity/run_estimate.py`

CLI entrypoint. Loads the panel, runs primary + IV + robustness, persists everything, returns a dict of `{kind: EstimateResult}`.

```bash
python -m analytics.elasticity.run_estimate \
    --domain swe \
    --as-of 2026-04-01 \
    --pre-registration v1.0 \
    [--db data/keo.duckdb] \
    [--artifacts data/artifacts]
```

### `analytics/reproducibility/`

- `mlflow_config.py:set_default_tracking_uri()` — defaults `MLFLOW_TRACKING_URI` to `data/mlruns/` if unset.
- `mlflow_config.py:log_estimate_to_mlflow(estimate, run_name)` — logs metrics, params, tags. Returns a copy of the estimate with `mlflow_run_id` set. No-ops if MLflow isn't installed.
- `data_versioning.py:dvc_status(repo_root)` — returns DVC tracking state.
- `container.py:container_digest()` — reads `/etc/keo-container-digest` if present; returns `"local"` otherwise.
- `reproduce.py` — the CLI for `make reproduce ESTIMATE_ID=...`.

### `analytics/R/`

R counterparts for cross-language verification. Auto-install dependencies if missing.

```bash
Rscript analytics/R/fixest_specs.R data/keo.duckdb swe
# → JSON: {"domain_id": "swe", "beta_hat": ..., "beta_se": ..., "epsilon_hat": ...}
```

---

## 9. Module reference — api/

### Architecture

FastAPI 0.115+ on Pydantic v2. Async-capable but the routes are currently synchronous because DuckDB calls are CPU-bound and blocking.

```
api/main.py                  app factory + middleware (request ID, timing, CORS)
api/config.py                pydantic-settings Settings
api/cli.py                   `python -m api.cli openapi --out docs/openapi.json`
api/Dockerfile               python:3.12-slim runtime
api/deps/db.py               DuckDB connection management (process-singleton, read-only)
api/models/                  Pydantic v2 response models
api/repositories/            DuckDB query repositories
api/services/domain_service  composes repos → response models
api/routes/                  one router per resource
api/tests/                   TestClient-based integration tests
```

### Routes

| Method | Path | Returns |
|--------|------|---------|
| GET | `/healthz` | liveness |
| GET | `/readyz` | readiness (DB ping) |
| GET | `/api/v1/version` | build metadata |
| GET | `/api/v1/domains` | `DomainSummary[]` (8 rows) |
| GET | `/api/v1/domains/{id}` | `DomainDetail` |
| GET | `/api/v1/domains/{id}/effort` | `EffortPoint[]` |
| GET | `/api/v1/domains/{id}/capability` | `CapabilityPoint[]` |
| GET | `/api/v1/domains/{id}/estimates` | `EstimateRecord[]` |
| GET | `/api/v1/estimates/{id}` | `EstimateRecord` |
| GET | `/api/v1/estimates/{id}/reproduce` | reproduction-bundle metadata |
| GET | `/api/v1/rollouts` | `AIRollout[]` |
| GET | `/openapi.json` | OpenAPI 3.1 spec |
| GET | `/docs` | Swagger UI |
| GET | `/redoc` | ReDoc |

`{id}` is constrained at the path level to `Literal["swe", "math", "stats", "med", "law", "acad", "enc", "cs"]`. Invalid values return 422 (Pydantic validation).

### Versioning

All public routes prefixed with `/api/v1/`. Breaking changes go to `/api/v2/`. Old versions deprecated for 6 months minimum.

### Read-only contract

The API has **no PUT/POST/DELETE on the public surface**. Repositories don't expose write methods. Estimate ingestion happens out-of-band (Prefect flow → PostgreSQL).

The admin surface (which would manage experts, trigger re-runs, etc.) is a separate FastAPI mount under `/admin/` that does not exist in v0.1.

### CORS, rate limiting, headers

Configured in `main.py`. Strict allow-list for origins; `GET, OPTIONS` only; credentials disabled. Strict-Transport-Security, X-Content-Type-Options, Referrer-Policy, Permissions-Policy, Content-Security-Policy headers set at the Next.js + ALB layer (see `frontend/next.config.mjs`).

Rate limiting via `slowapi` is configured but not wired in v0.1 (defaults to permissive). Production turns it on.

### Caching

Responses are cacheable. CDN (CloudFront) caches detail routes for 1 hour; estimate routes are cached indefinitely (estimates are immutable). ALB / Redis caching is optional in production; the API is fast enough without it for current traffic levels.

### Performance targets

- p50 < 50 ms for cached routes, < 100 ms uncached.
- p95 < 200 ms.
- p99 < 500 ms.

If a route exceeds these in prod, optimize or pre-compute.

---

## 10. Module reference — frontend/

Next.js 15 App Router with TypeScript strict. No `any`. No client-side state library — server components + URL state + React `useState` for the calibration slider.

### Routes

| Path | Notes |
|------|-------|
| `/` | landing page; heatmap, methodology teaser, eight domain cards |
| `/domains/{id}` | domain detail; header, effort series, capability series, specs table, caveats, reproduce metadata |
| `/methodology` | full methodology with sticky-aside TOC and interactive calibration slider |
| `/data` | data sources table |
| `/compare` | cross-domain ε̂ scatter |
| `/about` | team, funding, license |
| `/cite` | APA + BibTeX |
| `/api-docs` | API endpoint summary linking to `/docs` on the API |
| `/robots.txt` | generated route handler |
| `/.well-known/security.txt` | static |

### Charts

Hand-rolled inline SVG components in `frontend/components/charts/`:

- `DomainHeatmap.tsx` — eight rows × {name, ε̂ + CI, bar with CI band and threshold line}.
- `EffortTimeSeries.tsx` — line + AI-rollout markers + baseline-period band.
- `CapabilityTimeSeries.tsx` — composite κ in solid + three components in dashed gray.
- `ScatterCompare.tsx` — per-domain ε̂ point estimates with CI bars and threshold line.

All charts include an accessible `<table class="sr-only">` mirror for screen readers and follow the design-system rules for color (Okabe-Ito), threshold rendering (dashed accent line), and tooltips (static, never animated).

In v1+ these would migrate to Observable Plot per the design-system spec, but inline SVG is sufficient for v0.1 and ships zero client-side JS for charts.

### Calibration slider

`frontend/components/methodology/CalibrationSlider.tsx` is the only client component. It computes the structural denominator client-side (no API call) from the formula `-0.5 * (1 + 1/c)` and updates `epsilon_hat = beta_hat / denominator` as the slider moves.

### Design tokens

`frontend/styles/tokens.css` defines the six-token palette (`--ink`, `--paper`, `--surface`, `--rule`, `--mute`, `--accent`), the spacing scale (`--space-1` through `--space-9`), the layout widths (`--max-prose`, `--max-viz`, `--max-wide`), and the categorical chart palette.

Tailwind config (`frontend/tailwind.config.ts`) bridges the tokens into utility classes.

### Fonts

IBM Plex Serif / Sans / Mono via `next/font/google`. Loaded with `display: "swap"`. Production should self-host into `frontend/public/fonts/` (per `DESIGN_SYSTEM.md` §Typography).

### i18n scaffolding

All user-facing strings live in `frontend/lib/i18n/en.ts`. Component code references `strings.landing.title` rather than inline strings. Future translation just adds `lib/i18n/<locale>.ts`.

### API client

`frontend/lib/api.ts` is hand-authored against the FastAPI shapes. In production it would be auto-generated from `/openapi.json` via `openapi-typescript`. Server components call the typed methods directly; the data is fetched at request time (`dynamic = "force-dynamic"`) but cached for 60 s via `next: { revalidate: 60 }`.

### Performance budget

Per `DESIGN_SYSTEM.md`:

- Total JS ≤ 100 KB gzipped on the landing page.
- Total CSS ≤ 30 KB gzipped.
- LCP ≤ 1500 ms broadband, ≤ 3000 ms Slow 3G.
- Lighthouse perf ≥ 95.

---

## 11. Module reference — ingestion/

### Adapter contract

Every adapter under `ingestion/adapters/<source>/` exposes:

```python
def ingest(
    start_date: date,
    end_date: date,
    *,
    output_root: Path,
    cost_limit_usd: float = 5.0,
    resume: bool = True,
    dry_run: bool = False,
) -> IngestionReport: ...
```

Required behaviors (per `docs/prompts/09_MODULE_INGESTION_ADAPTER.md`):

- **Idempotency.** Output filenames are content-addressed: `<source>/<entity>/<yyyymm>/<sha256[:16]>.<ext>`.
- **Resumability.** Checkpoint after each (entity, time-bucket). PostgreSQL `obs.ingestion_checkpoints` is the source of truth.
- **Cost awareness.** Estimate before fetch; refuse if projected cost exceeds `cost_limit_usd` without explicit override.
- **Observability.** Structured logs (INFO start/complete, WARN retries, ERROR failures, CRITICAL data integrity); Prometheus metrics for records / bytes / duration / errors / cost.
- **Schema validation.** Every record validated against a Pydantic v2 schema. Failures go to a quarantine path. If quarantine count > 1% of total records, the flow fails.

### Stack Exchange (reference)

`ingestion/adapters/stack_exchange/` is the full reference implementation:

```
client.py        HTTP wrapper (fetcher; production target: Internet Archive 7z dumps)
parser.py        lxml.etree.iterparse stream parser
schemas.py       Post, IngestionReport
pipeline.py      Prefect flow: fetch → parse → archive → checkpoint
config.py        env-driven config
checkpoint.py    InMemoryCheckpoint (test) + PostgreSQL implementation (prod)
cost.py          S3 cost estimator
tests/           VCR + Hypothesis + integration tests against fixture
```

The fixture `tests/fixtures/posts.sample.xml` has 5 hand-curated rows covering question, answer, and out-of-window cases. Tests verify:

- All well-formed rows are streamed.
- Question vs. answer classification.
- Date parsing.
- Pipeline runs end-to-end on the fixture.
- Pipeline is idempotent (second run respects the checkpoint).
- `dry_run=True` returns a report without writing.
- `cost_limit_usd=0.0` raises `CostBudgetExceeded`.

### Skeletons

The other eight adapters (`github_archive`, `wikipedia`, `openalex`, `arxiv`, `pubmed`, `courtlistener`, `reddit`, `helm`) are skeletons that delegate to `ingestion/adapters/_skeleton.py:not_implemented_ingest`. They satisfy the type contract and pass `dry_run` smoke tests, but raise `NotImplementedError` if called without `dry_run=True`. Each has a `README.md` documenting the source, license, cadence, cost, and target phase.

### Orchestrator

`ingestion/flows/orchestrator.py:ingest_all(start_date, end_date, *, output_root, dry_run=True)` fans out to all adapters. The Stack Exchange adapter runs against its fixture; the others dry-run. Used by the nightly CI job to sanity-check the contract.

---

## 12. Module reference — transform/ (dbt)

dbt-core 1.8 with the DuckDB adapter. Profile name `keo`; target `dev` reads `KEO_DUCKDB_PATH` (default `../data/keo.duckdb`).

### Run locally

```bash
cd transform
uv run dbt deps              # install dbt_utils
uv run dbt seed --target dev # load CSV seeds
uv run dbt build --target dev
```

### Schema strategy

| Layer | Schema |
|-------|--------|
| Seeds | `seeds` |
| Staging | `staging` |
| Intermediate | `intermediate` |
| Marts | `analytics` |

Note: the dbt project builds `analytics.*`. The Python loader populates `obs.*` directly so the API works without dbt. **The two are independent paths producing equivalent data.** To make the API consume dbt's marts, change one schema reference in `api/repositories/panel_repo.py`.

### Tests

Generic tests on every column in marts:

- `not_null` where applicable
- `unique` on primary keys
- `accepted_values` on enums
- `relationships` on foreign keys
- `dbt_utils.accepted_range` for bounded numerics

Singular tests in `tests/singular/`:

- `assert_panel_has_no_gaps.sql` — every domain has a row for every month in the date spine.
- `assert_capability_index_in_range.sql` — every κ is in [0, 1].
- `assert_baseline_indexed_correctly.sql` — pre-AI mean of `effort_indexed` ≈ 100 per domain.

### Source freshness

Every source declares freshness in the `_<source>__sources.yml` block. `dbt source freshness` runs nightly. Failures alert via the Grafana pipeline-health dashboard.

### Lineage

`dbt docs generate` produces a clean acyclic graph. `dbt run-operation graph_check` runs in CI on every PR (would; not yet wired).

---

## 13. Module reference — infra/ (Terraform)

Terraform 1.7+. AWS region `us-east-1` primary, `us-west-2` for DR snapshots.

### Layout

```
infra/
├── bootstrap/            run once: creates the S3 state bucket + DynamoDB lock table
├── modules/
│   ├── network/          VPC, three subnet tiers, NAT, IGW, route tables
│   ├── data/             RDS Postgres 16, four S3 buckets (raw/derived/artifacts/logs), KMS
│   ├── compute/          ECS cluster, ALB, target group for API
│   ├── dns/              Route53 hosted zone + ACM certificate
│   ├── observability/    CloudWatch log groups
│   ├── ci/               GitHub OIDC IAM role
│   ├── secrets/          Secrets Manager wrappers
│   └── cost-control/     Budget alarms (50/80/100%)
└── environments/
    ├── dev/              db.t4g.small, single-AZ, retention 7d, $250/mo budget
    ├── staging/          db.r6g.large, multi-AZ, retention 14d, $800/mo budget
    └── prod/             db.r6g.xlarge, multi-AZ + DR replica, retention 30d, $2500/mo budget
```

### First-time setup

```bash
cd infra/bootstrap
terraform init
terraform apply -var "state_bucket_name=keo-tfstate-<your-aws-account-id>"
```

This creates the state bucket and lock table. Update `infra/environments/*/backend.tf` with the bucket name. Then per environment:

```bash
make infra-plan ENV=dev    # terraform plan -backend=false
make infra-apply ENV=dev   # gated by Makefile to non-prod
```

Production apply is gated by GitHub Actions environment approval — `make infra-apply ENV=prod` refuses; the only path is the `deploy-prod` workflow with manual approval.

### Sizing

| Resource | dev | staging | prod |
|----------|-----|---------|------|
| RDS instance | db.t4g.small | db.r6g.large | db.r6g.xlarge |
| RDS storage | 50 GB gp3 | 200 GB gp3 | 500 GB gp3 |
| RDS Multi-AZ | no | yes | yes |
| RDS backup retention | 7 d | 14 d | 30 d |
| RDS DR replica | none | none | us-west-2 |
| S3 versioning | on | on | on |
| S3 cross-region replication | off | off | on (raw bucket only) |
| AZ count | 2 | 2 | 3 |

### Cost guards

Built into the `cost-control` module:

- AWS Budget alarms at 50%, 80%, 100% of monthly budget.
- BigQuery project-level daily quota (1 TB dev, 5 TB prod) — set in adapter code, enforced at the project level.
- Public-access blocks on every S3 bucket (overriding requires PR explanation).
- CloudWatch log retention bounded (30 d dev, 90 d staging, 180 d prod).
- ECS service auto-rollback on health-check failure within 5 minutes.

### Status

**No infrastructure has been applied to any AWS account.** `make infra-plan ENV=dev` runs `terraform validate` locally without a backend. Applying for real requires the user's AWS credentials and PI sign-off.

---

## 14. Module reference — scripts/

### `generate_synthetic_data.py`

Deterministic seeded panel generator. See [§15 Synthetic data](#15-synthetic-data) for the math.

```bash
uv run python scripts/generate_synthetic_data.py --out data/synthetic --seed 20260427
```

Outputs:

```
data/synthetic/
├── panel.parquet           800 rows: 8 domains × 100 months
├── ai_rollouts.parquet     7 rows
├── domains.parquet         8 rows
└── manifest.json           seed, dates, sha256 of every artifact, target_epsilon
```

### `load_panel_into_duckdb.py`

Loads parquet into DuckDB under the `obs.*` schema:

```bash
uv run python scripts/load_panel_into_duckdb.py --in data/synthetic --db data/keo.duckdb
```

Tables created:

- `obs.mart_monthly_panel` (domain × month)
- `obs.dim_ai_rollouts`
- `obs.dim_domain`
- `obs.mart_estimates` (empty; populated by `run_estimate.py`)

`CREATE OR REPLACE` makes the loader idempotent.

### `postgres-init.sql`

Production schema for PostgreSQL. Loaded by `docker-compose.yml` on first boot. Defines:

- `keo.ingestion_checkpoints`
- `keo.expert_assessments` (PII-encrypted)
- `keo.mart_estimates`
- `keo.mart_monthly_panel`
- `keo.dim_domain` (with the eight domains seeded)

Note: PostgreSQL uses schema `keo` (no catalog conflict there); DuckDB uses schema `obs` (because the file is `keo.duckdb` and DuckDB elevates the file name to a catalog).

---

## 15. Synthetic data

### Why synthetic

![**Figure 4.** Synthetic AI capability index κ for the software-engineering domain, decomposed into its three components. Vertical dashed accents mark each AI rollout used as a DiD event.](figures/fig04_capability_swe.png){width=98%}

![**Figure 5.** Synthetic effort time series for software engineering, indexed to the pre-AI baseline mean. Shaded band: Jan 2018 – Oct 2022 (baseline period). Vertical accents: AI rollout dates.](figures/fig05_effort_swe.png){width=98%}

![**Figure 6.** Recovered ε̂ versus synthetic-target ε across all eight domains. Color bars are 95% bootstrap CIs; black tick marks are the targets. The dashed accent line is the AKO collapse threshold ε = 4.](figures/fig06_recovery.png){width=98%}

<!--FIGURE-INSERTED-->
Real ingestion across nine sources is several TB of data and weeks of bandwidth. The funding-demo build needs something runnable end-to-end. See ADR `docs/decisions/0004-synthetic-data-for-funding-demo.md`.

### How it's generated

For each domain `d`:

1. **Capability index** `κ_{d,t}`: smooth logistic ramps anchored at each AI rollout date, with domain-specific responsiveness (`ROLLOUT_RESPONSE` table). Three components — benchmark, adoption (lagged 3 months), expert (6-month trailing average) — each with small Gaussian noise. Composite is the unweighted mean, clipped to [0, 1].
2. **Marginal benefit shift**: from the FOC at default calibration, `Δlog(MB) = -1 · κ`.
3. **Effort**: `log(effort_t) = α_d + δ_d · t + γ · sin(2π · month_of_year / 12) + ε_d · Δlog(MB) + N(0, 0.04²)`.
4. **Indexed effort**: `100 · effort_t / mean(effort over baseline period)`.
5. **Secondary proxies**: `effort_t · exp(N(±0.05, 0.06²))` — same trend, different level.

`α_d` and `δ_d` (linear pre-trend) encode realistic facts like "Stack Overflow peaked 2014–2015 and has declined since."

### Calibration

Target ε̂ values are set per domain to match the proposal's wireframe heatmap:

| domain | target ε |
|--------|----------|
| swe | 0.83 |
| math | 1.21 |
| stats | 0.94 |
| med | 0.62 |
| law | 0.71 |
| acad | 1.42 |
| enc | 1.85 |
| cs | 1.13 |

When the estimator runs on the synthetic panel, it recovers these to within ±0.30 (verified end-to-end).

### Marking

Every artifact carries `data_provenance: synthetic`. The dashboard surfaces a banner on every page. The DB column on `obs.mart_estimates` enforces the `synthetic` | `real` enum.

---

## 16. Reproducibility contract

Every numerical result on the public dashboard must be reproducible from raw data with one command:

![**Figure 7.** The reproducibility triple. The triple `(input_data_hash, code_commit_sha, config_hash)` uniquely determines the result. `make reproduce ESTIMATE_ID=<id>` asserts agreement to 1e-4 on β̂ and ε̂.](figures/fig07_reproducibility.png){width=88%}

<!--FIGURE-INSERTED-->
```bash
make reproduce ESTIMATE_ID=keo-swe-v10-<short-hash>
```

This is the project's central credibility claim. RB-05 ("estimate doesn't reproduce") is automatically sev-1.

### What the contract requires

1. **Content-addressed raw data.** Every ingested file is named by its SHA-256.
2. **Versioned transformations.** dbt models are tracked in git; staging snapshots are tagged.
3. **Versioned analytics.** Every estimate stores the triple `(input_data_hash, code_commit_sha, config_hash)` as its identity.
4. **Frozen container.** A `Dockerfile.frozen` per release, plus a digest pinned in the estimate row.
5. **One-command rebuild.** `reproduce.sh` in each replication package builds the container, mounts the inputs, runs the analysis, and verifies outputs match `expected-outputs.json` to numerical tolerance.

### Reproduction bundle

For every published estimate, the system generates:

```
keo-replication-<estimate_id>/
├── README.md
├── reproduce.sh
├── manifest.json                # versions, hashes, dependencies
├── code/                         # frozen at the commit SHA
├── data/inputs/                  # the exact panel
├── data/expected-outputs.json
├── docker/Dockerfile.frozen
├── docs/methodology.pdf          # snapshot
└── CITATION.cff
```

Bundles are mirrored to **Zenodo** with a DOI on every release. The DOI appears on every dashboard page that uses the estimate.

### Numerical tolerance

`make reproduce` asserts `|β_new - β_published| < 1e-4` and `|ε_new - ε_published| < 1e-4`. Mismatch is sev-1.

### What "reproducibility" does not mean

- It does not mean *re-fetching* the upstream source today. Sources change. We reproduce against the archived snapshot.
- It does not mean *bit-for-bit identical bootstrap distributions*. Floating-point summation order can vary across BLAS versions; we tolerate `1e-4` on summary statistics.
- It does not mean a different team would get the same answer. Replication (independent re-implementation) is a separate, harder bar.

---

## 17. Testing strategy

### Coverage thresholds (CI-enforced)

| Layer | Threshold | Notes |
|-------|-----------|-------|
| Ingestion adapters | 80% | critical paths (parser, schema validation, checkpoint) at 95% |
| dbt | every column on marts | unique, not_null, accepted_values, custom |
| Analytics — estimation | 90% | + numerical regression goldens |
| Analytics — proxies, capability | 85% | |
| API | 85% | all routes covered by integration tests |
| Frontend (lib/) | 70% | |
| Frontend (components/) | 50% | UI churn |

PRs that drop below threshold without explicit justification fail CI.

### Test types

- **Unit** (pytest, vitest, testthat): pure functions; fast (< 100 ms per test).
- **Integration** (pytest with TestClient + DuckDB; docker-compose): real DB, real S3 (MinIO).
- **Property-based** (Hypothesis): every parser (no crash on well-formed input); every estimator (invariants like sample-size scaling).
- **Numerical regression** (pytest with goldens): committed reference outputs for fixed inputs.
- **Cross-language** (CI job): Python and R produce same β̂ to 1e-4.
- **Contract** (Schemathesis against the OpenAPI spec): every documented response matches the actual shape.
- **E2E** (Playwright; declared, not yet wired): critical user journeys.
- **Visual regression** (Chromatic / Percy; declared): landing, domain detail, methodology.
- **Load** (k6 weekly against staging; declared): 100 RPS sustained, 500 RPS spike.

### Fixtures

`tests/fixtures/` directories contain hand-curated test data. Fixtures are:

- Small (< 1 MB unless explicitly justified).
- Realistic but synthetic — never copies of production data.
- Version-controlled.
- Documented in a `README.md`.

### Flaky test policy

Flaky tests are quarantined immediately, an issue is opened, and the test is fixed or deleted within two weeks. Long-term flaky tests are not tolerated — they teach contributors to ignore failures.

### Mutation testing

For critical paths (estimators), `mutmut` runs nightly. Failures (i.e., mutations that no test caught) are filed as issues with the `test-gap` label.

---

## 18. Development workflow

### Branching

- `main` — protected. Merge via PR only.
- Feature branches: `feat/<area>-<short-description>`.
- Bug fixes: `fix/<area>-<short-description>`.
- Experiments: `exp/<id>`.

### Pull requests

Use `.github/PULL_REQUEST_TEMPLATE.md`. Pre-flight checklist:

- [ ] Tests pass locally and in CI
- [ ] Coverage thresholds met
- [ ] Type checking passes (mypy / tsc / lintr)
- [ ] dbt models compile and tests pass
- [ ] No secrets, API keys, or PII in code or commits
- [ ] No data in commits (use DVC)
- [ ] Analytics: regression tests pass against fixed input data
- [ ] Ingestion: cassette tests still pass
- [ ] Frontend: visual regression snapshot reviewed
- [ ] CHANGELOG.md updated
- [ ] If touching pre-registered code: amendment documented in `docs/decisions/`

Two reviewers required for `main` merges into security-sensitive paths (`api/middleware/`, `infra/`, secrets handling). One reviewer + passing CI for everything else.

### Code style

- **Python:** PEP 8 + ruff (line 100). Type hints mandatory in production. Pydantic v2 for data contracts.
- **TypeScript:** strict mode. No `any`. Prefer `unknown` and narrow.
- **R:** tidyverse style; targets package for pipelines.
- **SQL:** dbt style guide. Snake case. No `SELECT *` in marts.
- **Markdown:** ATX headings, line ≤ 100, two-line breaks between sections.

### Pre-commit hooks

Configured in `.pre-commit-config.yaml`:

- ruff (lint + format)
- gitleaks (secret scanning)
- terraform fmt + validate
- prettier (frontend)
- dbt parse

Activate with:

```bash
pre-commit install
```

### When you encounter ambiguity

Stop. Don't guess. Open an issue with `help-wanted`. Never silently impute, drop rows, or coerce types.

### What you should NOT do without explicit approval

- Add a new data source.
- Change pre-registered specifications.
- Modify production marts (downstream consumers depend on them).
- Touch `infra/environments/prod/`.
- Publish to the public dashboard.
- Run estimations on full-population data (cost-significant).
- Modify the public README without proofreading by PI.

---

## 19. CI/CD

GitHub Actions workflows in `.github/workflows/`:

| Workflow | Trigger | Purpose |
|----------|---------|---------|
| `ci.yml` | every push / PR | lint, typecheck, tests, dbt build, terraform validate, gitleaks |
| `deploy-staging.yml` | push to `main` | build images → push to ECR → terraform apply staging → smoke test |
| `deploy-prod.yml` | tag `v*` | same as staging but to prod, gated by manual approval |
| `nightly.yml` | daily 03:23 UTC | ingestion smoke tests, infra drift check |

All deploys use **OIDC** (no long-lived AWS credentials in GitHub).

### Status of v0.1 workflows

The four workflow files exist locally but were not pushed to the repo in the initial push because the gh OAuth token lacked the `workflow` scope. To upload them:

```bash
gh auth refresh -h github.com -s workflow
git add .github/workflows
git commit -m "Add CI/CD workflows"
git push
```

After that push, CI runs on every commit. Expect early CI failures until the toolchain (uv, pnpm, dbt, terraform) is provisioned consistently in the runners.

### Codecov

Configured in `ci.yml`. Activate by setting the `CODECOV_TOKEN` GitHub secret.

### Dependabot

Configured in `.github/dependabot.yml` for pip, npm, github-actions, and terraform. Weekly auto-PRs for security patches; we don't auto-merge.

### CODEOWNERS

Defined in `.github/CODEOWNERS`. Default owner: `@russellhanson`. `analytics/elasticity/` and `PRE_REGISTRATION.md` require additional sign-off from the econometrician once that role is staffed.

---

## 20. Operations

### On-call

![**Figure 8.** Severity ladder. Response time and communication scale with public visibility of the issue. Sev-1 is reserved for user-visible failures and reproducibility breakage.](figures/fig10_severity.png){width=98%}

<!--FIGURE-INSERTED-->
Initially 100% PI. After phase 3, 50/50 weekly rotation with one engineer who has been with the project ≥ 3 months.

Response times:

- Sev-1: 15 min business hours, 30 min off-hours.
- Sev-2: business hours; queue overnight.

### Severity levels

| Sev | Definition | Examples | Response |
|-----|------------|----------|----------|
| 1 | Public dashboard down or showing wrong data | dashboard 5xx, displayed numbers don't match, security breach | page immediately |
| 2 | Significant degradation | API slow, one domain page broken, ingestion stuck | page during business hours |
| 3 | Bug with workaround | typo, stale data on one panel | file an issue |
| 4 | Internal-only | dev environment broken, monitoring noisy | file an issue |

### Runbooks

`docs/runbooks/`:

- RB-01 — API returning 5xx
- RB-02 — Dashboard shows stale data
- RB-03 — Cost alarm fires
- RB-04 — Ingestion adapter failing
- **RB-05 — Estimate doesn't reproduce (always sev-1)**
- RB-06 — RDS disk fills
- RB-07 — TLS certificate near expiry
- RB-08 — Public S3 bucket exposed
- RB-09 — Frontend / API deploy fails health check
- RB-10 — Sev-1 alert during off-hours
- RB-infra-apply-failure — Terraform apply fails partway through

### Post-mortems

Mandatory for sev-1 and sev-2. Drafted within 5 business days into `docs/postmortems/<date>-<short-title>.md`. Format: summary / timeline (UTC) / root cause / contributing factors / what went well / what went poorly / action items with owners and due dates.

Blameless. Goal is system improvement.

### Status page

`status.knowledge-elasticity.org` — public, honest, brief. Update within 15 minutes of any sev-1, every 30 minutes until resolved. Statuspage.io or self-hosted Cachet.

### Maintenance windows

- Standard: Tuesdays 14:00–16:00 UTC, posted 7 days in advance.
- Emergency: as needed, with as much notice as possible.

### Capacity planning

Monthly review of S3 / RDS / archive storage growth, ECS utilization, BigQuery query volume, CloudFront bandwidth. Anything on track to exceed budget within 90 days files a capacity-planning issue.

---

## 21. Security and data governance

See `docs/prompts/18_SECURITY.md` and `docs/prompts/17_DATA_GOVERNANCE.md` for the full policy. Highlights:

### Threats taken most seriously

1. **Tampering with published numbers** (existential — credibility is our only asset).
2. **Public S3 bucket misconfiguration.**
3. **Credential leakage in code or logs.**
4. **Vulnerable dependency exploited.**

### Defense layers

- gitleaks, semgrep, bandit, eslint-plugin-security on every PR.
- Two reviewers for security-sensitive paths.
- Lockfiles committed (`uv.lock`, `pnpm-lock.yaml`).
- Dependabot weekly for security patches.
- AWS Secrets Manager only — never SSM Parameter Store, never `.env` in repos.
- OIDC for CI. No long-lived AWS credentials.
- KMS encryption at rest. TLS 1.2+ in transit.
- CloudTrail in all regions. GuardDuty in all environments. VPC flow logs in staging + prod.
- Strict CSP, HSTS, X-Content-Type-Options, Referrer-Policy headers.
- Rate limiting per IP.

### Data classification

| Class | Examples | Storage | Access |
|-------|----------|---------|--------|
| Public-source | Stack Overflow dumps, Wikipedia, OpenAlex | S3 (versioned, encrypted) | engineering team |
| Public-derived | our marts, indices, estimates | S3 + Postgres | public via API |
| Restricted-source | UpToDate edits (if licensed) | separate KMS bucket | named individuals only |
| PII / sensitive | Expert survey responses (with names), email | encrypted Postgres, separate DB | PI + project admin only |

### What we never collect

- End-user PII via the dashboard. No accounts. No login. No tracking pixels.
- Source-individual PII at scale. Usernames are aggregated immediately at ingestion and never propagate past staging.
- Reddit user content. Aggregates only.

### Right of deletion

`privacy@knowledge-elasticity.org`. Acknowledged within 7 days, completed within 30 days unless legal hold applies.

### Vulnerability disclosure

`security@knowledge-elasticity.org`. Policy at `/.well-known/security.txt`. 5-business-day acknowledgment, 90-day disclosure window, no legal action against good-faith researchers.

---

## 22. Pre-registration discipline

The pre-registration is **binding**. Hidden amendments are research misconduct. Visible amendments are normal science.

### Without an amendment, you can

- Run any pre-registered specification.
- Run any pre-registered robustness check.
- Run new exploratory analyses, **clearly labeled "exploratory" in all outputs**.

### With an amendment, you can

- Add a specification we'll treat as primary.
- Remove a pre-registered specification.
- Change the operational definition of an effort proxy.
- Change the AI capability index methodology.
- Add a domain.
- Change the multiple-testing correction.

### Amendment process

1. Draft `docs/decisions/preregamendment-<YYYYMMDD>-<short-name>.md`. State what is changing, why, and whether the change is informed by results we've already seen.
2. Sign-off from PI and econometrician.
3. Update the OSF pre-registration with a new version. Old version remains visible.
4. Disclose in any paper or release that contains affected analyses.

### v0.1 status

`PRE_REGISTRATION.md` ships intact. It has not been signed, has no OSF DOI, and has no AEA Registry ID. Until those are filled and posted publicly, **no analyses claiming "primary" status may run** — the synthetic-data demo is fine because no claims are being made.

ADR `docs/decisions/0005-quarterly-cadence-amendment-candidate.md` is a proposed amendment (drop monthly cadence in favor of quarterly) that requires signing before becoming binding.

---

## 23. Release process

### Versioning

![**Figure 9.** 24-month phased delivery plan from the proposal. v0.1 sits at month 0; phase 1 (Foundation) is the next milestone.](figures/fig09_phases.png){width=98%}

<!--FIGURE-INSERTED-->
[Semantic Versioning](https://semver.org/). Format: `vMAJOR.MINOR.PATCH`.

- `v0.x` — pre-launch builds.
- `v1.0` — phase 6 release per the proposal.
- Breaking changes bump MAJOR. Old API versions stay live for 6 months.

### Release checklist

- [ ] CHANGELOG.md updated under a new version heading.
- [ ] All tests pass on `main`.
- [ ] Replication package generated and tested by an external reviewer.
- [ ] Snapshot DOI minted on Zenodo.
- [ ] OG cards regenerate.
- [ ] Press release reviewed by PI + econometrician + non-specialist reader.
- [ ] AKO authors notified per phase 7 commitments.
- [ ] git tag `v<version>`.
- [ ] Push tag → triggers `deploy-prod` workflow.
- [ ] Manual approval in GitHub Actions.

### Release cadence

Lean recommendation (ADR 0005): quarterly publishing. Each release tags a Zenodo DOI and a frozen replication package.

---

## 24. API reference

OpenAPI 3.1 spec lives at `/openapi.json` on a running API. Swagger UI at `/docs`, ReDoc at `/redoc`.

### Endpoints

#### `GET /healthz`

```json
{"status": "ok", "version": "0.1.0", "environment": "dev", "database_reachable": true}
```

Liveness probe. Returns 200 if the process is up.

#### `GET /readyz`

Same shape as `/healthz`. Returns 200 if the database is reachable; 503 if not.

#### `GET /api/v1/version`

```json
{"version": "0.1.0", "environment": "dev", "data_provenance": "synthetic"}
```

#### `GET /api/v1/domains`

`DomainSummary[]` — eight rows.

```json
[
  {
    "domain_id": "swe",
    "name": "Software Engineering",
    "primary_effort_proxy": "Stack Overflow Q&A volume",
    "capability_anchor": "HumanEval, SWE-bench",
    "sort_order": 1,
    "epsilon_hat": 0.83,
    "epsilon_ci_lower": 0.61,
    "epsilon_ci_upper": 1.05,
    "above_threshold": false,
    "threshold": 4.0,
    "latest_estimate_id": "keo-swe-v10-abc",
    "latest_estimate_at": "2026-04-01T00:00:00",
    "data_provenance": "synthetic"
  },
  ...
]
```

#### `GET /api/v1/domains/{id}`

`DomainDetail` — extends `DomainSummary` with `description`, `n_observations`, `distance_from_threshold`. Returns 422 for unknown id.

#### `GET /api/v1/domains/{id}/effort`

`EffortPoint[]` — monthly effort series.

```json
[
  {"month": "2018-01-01", "effort_primary": 60128.4, "effort_indexed": 100.5, "is_post_ai": false},
  ...
]
```

#### `GET /api/v1/domains/{id}/capability`

`CapabilityPoint[]` — monthly κ + three components.

#### `GET /api/v1/domains/{id}/estimates`

`EstimateRecord[]` — all specifications (and robustness alternatives) for one domain.

#### `GET /api/v1/estimates/{estimate_id}`

`EstimateRecord` — single estimate by deterministic ID.

#### `GET /api/v1/estimates/{estimate_id}/reproduce`

```json
{
  "estimate_id": "keo-swe-v10-abc",
  "command": "make reproduce ESTIMATE_ID=keo-swe-v10-abc",
  "code_commit_sha": "9970bc9...",
  "container_digest": "sha256:...",
  "input_data_hash": "...",
  "input_data_version": "2026-04-01",
  "mlflow_run_id": "...",
  "expected_outputs": {
    "beta_hat": -0.83,
    "epsilon_hat": 0.83,
    "epsilon_ci_lower": 0.61,
    "epsilon_ci_upper": 1.05
  },
  "data_provenance": "synthetic"
}
```

#### `GET /api/v1/rollouts`

`AIRollout[]` — known AI rollout dates used as DiD events.

### Rate limiting

Configured in `api/config.py`:

```python
rate_limit_per_minute: int = 100
rate_limit_per_hour: int = 1000
```

Active in production. 429 responses include `Retry-After`.

### CORS

Allow-list in `Settings.cors_origins`:

```
http://localhost:3000
https://knowledge-elasticity.org
https://www.knowledge-elasticity.org
https://staging.knowledge-elasticity.org
```

`GET, OPTIONS` only. Credentials disabled.

---

## 25. Configuration reference

Environment variables (`.env.example` for the full list). All `KEO_*`-prefixed vars are read by the API; the Python workspace reads its own subset.

| Variable | Default | Description |
|----------|---------|-------------|
| `KEO_ENV` | `dev` | `dev` / `staging` / `prod` |
| `KEO_LOG_LEVEL` | `INFO` | Python logging level |
| `KEO_DATABASE_URL` | (none) | PostgreSQL DSN; falls back to DuckDB locally |
| `KEO_DUCKDB_PATH` | `./data/keo.duckdb` | Path to the local DuckDB file |
| `KEO_S3_ENDPOINT_URL` | `http://localhost:9000` | MinIO locally; AWS S3 in prod |
| `KEO_S3_ACCESS_KEY` | `admin` | MinIO admin |
| `KEO_S3_SECRET_KEY` | `admin1234` | MinIO admin |
| `KEO_S3_BUCKET_RAW` | `keo-raw` | raw archives |
| `KEO_S3_BUCKET_DERIVED` | `keo-derived` | derived datasets |
| `KEO_S3_BUCKET_ARTIFACTS` | `keo-artifacts` | reproduction bundles |
| `MLFLOW_TRACKING_URI` | `./data/mlruns` | MLflow tracking dir/URI |
| `PREFECT_API_URL` | `http://localhost:4200/api` | Prefect server |
| `KEO_REDIS_URL` | (none) | optional response cache |
| `NEXT_PUBLIC_API_URL` | `http://localhost:8000` | API URL exposed to the browser |
| `KEO_API_URL` | `http://localhost:8000` | API URL used in server components |
| `SENTRY_DSN` | (none) | optional |
| `CLERK_SECRET_KEY` | (none) | admin auth (not used in v0.1) |
| `NCBI_API_KEY` | (none) | PubMed adapter (phase 5) |
| `GITHUB_BIGQUERY_PROJECT` | (none) | GitHub Archive adapter (phase 2) |
| `OPENALEX_EMAIL` | (none) | OpenAlex adapter (phase 4) |
| `AWS_ROLE_ARN` | (none) | OIDC role for CI |
| `AWS_REGION` | `us-east-1` | |

---

## 26. Troubleshooting / FAQ

### `make seed` fails with "DuckDB file not found"

Run `make seed` from the repo root, not from a subdirectory. The default path `data/keo.duckdb` is relative to the working directory.

### `make seed` fails with "Required module 'pandas.core.arrays.arrow.dtype'"

Old DuckDB (≤ 0.9) is incompatible with newer pandas. `pyproject.toml` pins `duckdb>=1.0`. Run `uv sync` to fix.

### dbt build fails: "Schema with name obs does not exist"

The Python loader populates `obs.*`; dbt creates `analytics.*`. If you want dbt to read from `obs.*`, run `make seed` first to ensure the loader has populated the schema. If you only ran `dbt seed && dbt build`, the staging models will fail because they reference the loader's source.

### Frontend renders blank pages

The frontend reads from the API at `KEO_API_URL` (server) and `NEXT_PUBLIC_API_URL` (browser). If the API is not running, pages render with empty arrays. Check `make dev` brought the API up: `curl localhost:8000/healthz`.

### Estimator recovers ε̂ outside the expected range

Synthetic data is deterministic for a given seed. If you changed the seed in `scripts/generate_synthetic_data.py` you'll get a different panel and different ε̂ values. The recovery tolerance in `analytics/tests/test_reduced_form.py` is ±0.30; values outside that with the default seed indicate a bug.

### `make infra-plan` fails: "AWS credentials not found"

Expected. Locally we run `terraform init -backend=false` (configured in `make infra-plan`) which doesn't need AWS credentials. If you see a credentials error, check that the Makefile target uses `-backend=false`.

### CI "lint-py" fails on a fresh clone

The `lint` job assumes a clean `uv.lock`. If you've made changes without running `uv sync && uv lock`, regenerate.

### Pre-registration is unsigned but I want to publish a number

You don't. Sign the pre-registration first. ADR 0005 + `docs/policy/audit-2026.md` cover the process.

### The repo's GitHub Actions are missing

The four workflow files exist locally but were not pushed in the initial commit because the gh OAuth token lacked the `workflow` scope. See [§19 CI/CD](#19-cicd) for the one-step fix.

---

## 27. Glossary

- **AKO** — Acemoglu, Kong, and Ozdaglar (2026), "AI, Human Cognition and Knowledge Collapse," NBER Working Paper 34910.
- **β̂ (beta-hat)** — reduced-form coefficient on the AI capability index κ.
- **CI** — confidence interval. KEO defaults to 95%, always reported, never replaced by SE alone in user-facing prose.
- **dbt** — data build tool. Industry-standard SQL transformation framework. KEO uses dbt-core with the DuckDB adapter.
- **DiD** — difference-in-differences. The primary identification strategy.
- **DVC** — Data Version Control. Tracks data files alongside git.
- **ε (epsilon)** — effort elasticity. Recovered from β̂ via `ε = -β̂` at default calibration.
- **ε > 4** — the AKO collapse threshold. The single inequality that determines whether the multiple-equilibria knowledge-collapse regime applies.
- **F statistic** — Kleibergen-Paap rk Wald F (in the IV specification). KEO refuses to report ε̂ if F < 10.
- **HC3** — heteroskedasticity-consistent standard errors, version 3 (MacKinnon-White). The default for OLS in this codebase.
- **κ (kappa)** — composite AI capability index, ∈ [0, 1].
- **MLflow** — experiment-tracking framework. Every estimate run logs to MLflow with full provenance.
- **OIDC** — OpenID Connect. Used for short-lived AWS credentials in GitHub Actions.
- **OSF** — Open Science Framework. Where the pre-registration is publicly posted with a DOI.
- **Pre-registration** — the binding identification strategy locked before any analysis runs. See `PRE_REGISTRATION.md`.
- **Reproducibility** — the property that `(data_hash, code_sha, config_hash)` uniquely determines the output. The project's central credibility claim.
- **τ_A (tau_A)** — AI signal precision in the AKO model. Linearly proxied by κ.
- **uv** — Python package manager / virtualenv manager. Faster and more reproducible than pip.
- **Wild-cluster bootstrap** — the inference method specified in the prompts for clustered data with few clusters. v0.1 uses residual bootstrap (per-domain time-series); the wild-cluster variant lands when cross-domain pooled estimation is promoted from exploratory.

---

## End matter

- **Maintainer:** Russell Hanson (russell@knowledge-elasticity.org)
- **License:** MIT (code), CC BY 4.0 (documentation)
- **Repository:** <https://github.com/russell0/KnowledgeElasticityProject>
- **Issues:** GitHub Issues. Use labels `ingestion`, `analytics`, `frontend`, `infra`, `docs`, `research`, `breaking`.
- **Security:** `security@knowledge-elasticity.org`; see `/.well-known/security.txt`.
- **Pre-registration:** OSF DOI pending; AEA RCT Registry ID pending.

This manual is updated whenever a meaningful architectural decision is taken. Document version is `KEO v0.1.0 / 2026-04-30`.
