# PROMPT 04 — Phase 2: First-Domain Analysis (Months 4–6)

## Context to load before starting

- `00_CLAUDE.md`
- `02_PRE_REGISTRATION.md` (now signed and locked)
- `docs/methodology/identification.md` (the version produced in phase 2.1)
- `ingestion/adapters/stack_exchange/README.md`

## Your goal in this phase

Take a single domain — software engineering — all the way through the analysis pipeline. Build the GitHub Archive ingester, build the AI capability index, build the elasticity estimation modules, run all pre-registered specifications, document everything, and produce an internal report that the PI and econometrician can review.

Phase 2 success means: we have a defensible elasticity estimate for software engineering with all pre-registered specifications, robustness checks, and a methodology writeup.

## What you build in phase 2

### 2.1 Methodology document

Before any code, finalize `docs/methodology/identification.md`. It mirrors PRE_REGISTRATION.md but is written for technical readers who will implement and review the analysis. Include:
- Full mathematical derivation from the AKO first-order condition to the estimating equation.
- Justification of every parameter calibration choice.
- Explicit list of identifying assumptions with the implied falsification tests.
- Correspondence between methodology sections and code modules.

This document is reviewed by the econometrician advisor before any code is written.

### 2.2 GitHub Archive ingester

Build `ingestion/adapters/github_archive/` following the Stack Exchange adapter pattern. Differences:

- Source is BigQuery, not bulk dumps. The adapter executes parameterized SQL against `githubarchive:day.*`.
- Cost per query is non-trivial; the adapter must (a) estimate query cost via dry-run before running, (b) refuse to execute queries projected to cost more than $10 without explicit override, (c) cache results aggressively in S3.
- We extract aggregates only, not raw events. The aggregations are documented in `ingestion/adapters/github_archive/queries.sql` with one query per derived metric.

Aggregations to compute:
- Monthly commit counts by language (top 50 languages).
- Monthly README/documentation commit counts.
- Monthly PR counts and review comment counts.
- Monthly issue counts.
- Monthly novel-bug-report counts (issues opened that aren't closed within 24h, as a proxy for genuine problems).

All results land in `transform/staging/github_archive/`.

### 2.3 dbt models for software engineering

In `transform/models/`:

**Staging:** one model per source entity (already exists for Stack Exchange; add for GitHub Archive).

**Intermediate:**
- `int_swe_effort_monthly` — joins Stack Exchange + GitHub Archive into a unified monthly effort table for software engineering.
- `int_swe_effort_indexed` — adds the indexing to baseline period (Jan 2022 = 100).
- `int_capability_components` — the three capability index components (frontier benchmark, adoption, expert assessment) for swe.
- `int_capability_index` — the composite κ_{swe,t}.

**Marts:**
- `mart_domain_monthly_panel` — the final panel that estimation consumes. One row per (domain, month). Columns include effort proxies (primary + secondaries), AI capability index and components, AI rollout flags, control variables.
- `mart_specifications` — table of all pre-registered specifications with their config.
- `mart_estimates` — populated by the analytics layer; phase 2 just creates the schema.

Every mart has dbt tests for every column. Every column has a description. Lineage must compile cleanly.

### 2.4 Effort proxy module

In `analytics/effort_proxies/`, build:

- `loaders.py` — pulls the effort panel from the database with versioning.
- `transforms.py` — indexing, deflation by population growth, seasonal adjustment (X-13ARIMA-SEATS via `statsmodels.tsa.x13`).
- `validators.py` — pre-flight checks: no missing months, no impossible negative values, baseline period coverage, structural break tests.
- `tests/` — full coverage with synthetic data fixtures.

The module's API is a single function `load_effort_panel(domain_id, version, transforms=[...])` that returns a versioned, validated DataFrame.

### 2.5 AI capability index module

In `analytics/capability_index/`, build:

- `benchmarks.py` — pulls HELM and benchmark results from `helm` ingestion adapter (build this adapter as part of this work). Maps benchmarks to domains via a curated mapping in `analytics/capability_index/benchmark_domain_map.yaml`.
- `adoption.py` — pulls adoption indicators from public surveys.
- `experts.py` — interface to the quarterly expert assessment system. Phase 2 uses placeholder synthetic data; the real survey system goes online in phase 3.
- `compose.py` — combines the three into the composite index.
- `validators.py` — checks for monotonicity violations, missing components, expert-assessment coverage.

The composite index publishes one number per domain per month with full provenance: a JSON document recording which benchmarks, surveys, and assessments contributed.

### 2.6 Elasticity estimation modules

In `analytics/elasticity/`, build:

**`reduced_form.py`** — implements the primary specification (4.1 in pre-registration). Returns:
- Point estimate β̂.
- Cluster-robust standard error.
- 95% CI via wild-cluster bootstrap (1000 iterations).
- Implied ε̂ via the structural step (4.2).
- Full diagnostic plots saved to MLflow as artifacts.

**`structural.py`** — the structural recovery step. Given β̂ from reduced form, compute ε̂. Sensitivity bounds across the calibration range.

**`iv.py`** — instrumental variables specification (4.3). Two-stage least squares with proper weighting. Reports Kleibergen-Paap rk Wald F. Refuses to report ε̂ if F < 10 (returns explicit "weak instruments" failure).

**`synthetic_control.py`** — synthetic control for sharp shocks (4.4). Uses `pysyncon` library. Donor pool selection follows pre-registration. Permutation inference for significance.

**`robustness.py`** — wraps the eight pre-registered robustness checks into one function `run_robustness_suite(domain_id, primary_estimate)` that returns a structured report.

**`run_estimate.py`** — the entry point. Loads data, runs all specifications, logs to MLflow, writes results to PostgreSQL `mart_estimates`.

Each module:
- Has its own test suite with fixed-seed numerical regression tests against reference outputs.
- Logs every intermediate computation to MLflow.
- Emits structured logs for every step.
- Supports a `--dry-run` mode that validates inputs without running expensive computations.

### 2.7 R fallback for high-dimensional FE

The `fixest` R package handles high-dimensional fixed effects faster and more reliably than Python alternatives. For specifications with > 1000 fixed effects, the Python pipeline shells out to R via `rpy2`.

In `analytics/R/`:
- `fixest_specs.R` — implements the same specifications as `reduced_form.py` for cross-validation.
- `synth_control.R` — implements synthetic control via the `Synth` package as a cross-check.

Every Python estimate has a corresponding R estimate. The CI check `analytics-cross-validate` runs both and asserts that point estimates agree to within 0.001.

### 2.8 MLflow setup

`analytics/reproducibility/mlflow_config.py` standardizes MLflow usage:
- Every estimate run records: input data hash, code SHA, full parameter config, all CIs, all diagnostics, all robustness check results.
- Tags include domain_id, specification_id, pre-registration version.
- Artifacts include all plots, all bootstrap distributions as parquet.

Every estimate has a unique `estimate_id` that uniquely identifies the (data, code, config) triple. The dashboard reads from this ID.

### 2.9 First end-to-end run

After all of the above is built and tested:

1. Run the full pipeline for software engineering against real data.
2. Generate all figures for the domain detail page.
3. Write the internal report `docs/research/swe_phase2_report.md` covering:
   - Data summary and quality assessment.
   - Effort proxy time series and observations.
   - Capability index time series and observations.
   - All specification results with CIs.
   - All robustness check outcomes.
   - Caveats and known confounders specific to software engineering.
   - Comparison of point estimate to the threshold ε = 4.
4. Schedule a review meeting with PI and econometrician.

### 2.10 Methodology page (frontend)

While the analyst writes the methodology document, build the public-facing methodology page in the frontend. This page exists during phase 2 but is not yet linked from any public navigation. It will be reviewed and edited many times before phase 3 launch.

Implement the interactive calibration slider. The slider's effect on ε̂ is computed client-side from a published lookup table, so no API call is needed during interaction.

## Success criteria for phase 2

- [ ] Methodology document complete and signed off by econometrician.
- [ ] GitHub Archive ingester operational with cost controls verified.
- [ ] All dbt models for SWE domain compile and pass tests.
- [ ] Effort proxy and capability index modules tested and producing valid outputs.
- [ ] All five estimation specifications produce results for software engineering.
- [ ] Cross-validation between Python and R agrees to within numerical tolerance.
- [ ] All eight robustness checks run cleanly and produce structured reports.
- [ ] First internal report (`swe_phase2_report.md`) reviewed and accepted.
- [ ] Methodology page implemented in frontend (not yet public).
- [ ] MLflow records full provenance for at least one canonical estimate.

## What NOT to do in phase 2

- Don't add other domains yet. Discipline of going deep on one domain forces robustness in the framework.
- Don't publish anything publicly. The dashboard goes live in phase 3.
- Don't tune any specification to produce particular results. The pre-registered specifications are the headline; everything else is robustness.
- Don't shortcut the robustness checks because the headline result is "boring." Null results are first-class.

## Critical sanity checks before phase 3

Before declaring phase 2 complete, verify:

1. **Placebo passes.** Running the primary specification on pre-AI data should produce a near-zero coefficient with appropriate CI overlap of zero.

2. **Pre-trends test passes.** No pre-existing trend that mechanically produces our estimate.

3. **Specification-curve analysis.** The estimate should be relatively stable across reasonable specification choices. If small choices flip the sign of ε̂, that's a sign the data isn't supporting the estimate.

4. **Cross-validation agreement.** Python and R results should match to numerical tolerance.

If any of these fail, do NOT paper over them. Document the failure in the internal report and discuss with PI.

## Hand-off

When phase 2 is complete, file an issue titled `[PHASE-2-COMPLETE] First-domain analysis milestone` listing:
- Headline ε̂ for software engineering with full CI.
- Link to the internal report.
- Link to the canonical MLflow run.
- Status of all robustness checks.
- Recommendations for phase 3 (which domain to add second, any methodological refinements needed).

Then stop. Phase 3 begins after PI sign-off and econometrician sign-off.
