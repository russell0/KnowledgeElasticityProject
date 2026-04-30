# PROMPT 11 — Module Spec: Estimation Pipeline

## When to use this prompt

When implementing or modifying any code in `analytics/elasticity/` or related modules. This is the heart of the project. Mistakes here invalidate findings.

## Pre-flight (mandatory, no skipping)

1. Read `00_CLAUDE.md`.
2. Read `02_PRE_REGISTRATION.md` IN FULL.
3. Read `docs/methodology/identification.md`.
4. Read existing modules in `analytics/elasticity/` if any.
5. Check `docs/decisions/` for any prior amendments to pre-registration.

If you don't fully understand the math by the time you finish reading: stop, ask, do not proceed.

## Architecture

```
analytics/
├── effort_proxies/       # measurement: how do we observe effort?
├── capability_index/     # measurement: how do we observe AI capability?
├── elasticity/
│   ├── reduced_form.py       # primary specification
│   ├── structural.py         # ε recovery from reduced-form β
│   ├── iv.py                 # instrumental variables
│   ├── synthetic_control.py  # sharp shock identification
│   ├── panel.py              # within-developer panel (exploratory)
│   ├── robustness.py         # the eight pre-registered robustness checks
│   ├── run_estimate.py       # orchestrator
│   └── tests/
├── R/
│   ├── fixest_specs.R
│   └── synth_control.R
└── reproducibility/
    ├── mlflow_config.py
    ├── data_versioning.py
    └── container.py
```

## Mandatory contracts

### Every estimation module produces an `EstimateResult`

```python
class EstimateResult(BaseModel):
    estimate_id: str            # unique, deterministic from inputs
    domain_id: DomainId
    specification_id: SpecId    # links to pre-registered spec or "exploratory"
    
    # Point estimates
    beta_hat: float             # the reduced-form coefficient
    epsilon_hat: float          # the structural elasticity
    
    # Uncertainty
    beta_se: float              # cluster-robust SE
    epsilon_ci_lower: float     # 95% CI on epsilon
    epsilon_ci_upper: float
    bootstrap_distribution: list[float]  # full distribution as a list
    
    # Diagnostics
    n_observations: int
    n_clusters: int
    n_periods: int
    f_statistic: Optional[float]   # for IV; None otherwise
    placebo_pvalue: Optional[float]  # if the estimate has a placebo test
    
    # Provenance
    input_data_hash: str
    input_data_version: str
    code_commit_sha: str
    config_hash: str
    mlflow_run_id: str
    container_digest: str
    
    # Metadata
    estimated_at: datetime
    estimator_name: str         # e.g., "reduced_form_did_v1"
    notes: str                  # human-readable analyst notes
```

This object is the only thing that flows downstream. Don't return DataFrames or dicts; return `EstimateResult`.

### Every module logs to MLflow

```python
with mlflow.start_run(run_name=estimate_id) as run:
    mlflow.log_params(config.model_dump())
    mlflow.log_metric("beta_hat", result.beta_hat)
    mlflow.log_metric("epsilon_hat", result.epsilon_hat)
    mlflow.log_metric("ci_lower", result.epsilon_ci_lower)
    mlflow.log_metric("ci_upper", result.epsilon_ci_upper)
    mlflow.log_artifact(diagnostic_plots_path)
    mlflow.log_artifact(bootstrap_distribution_parquet)
    mlflow.set_tag("domain_id", domain_id)
    mlflow.set_tag("specification_id", spec_id)
    mlflow.set_tag("pre_registration_version", PR_VERSION)
```

Every metric and parameter logged. Every diagnostic plot saved as an artifact. Every bootstrap distribution saved as parquet.

### Determinism

Given identical inputs (data hash, code SHA, config), the estimator must produce identical outputs. This means:
- Set NumPy and Python random seeds explicitly.
- Set R seeds explicitly.
- Log the seed in the config.
- Use stable sort orders everywhere (no implicit dependency on insertion order).

Determinism is verified by a CI check that runs the same estimate twice and asserts identical outputs.

### Cross-language verification

For every Python estimator, there is an R counterpart in `analytics/R/`. CI runs both and asserts that:
- Point estimates agree to within 1e-4.
- Standard errors agree to within 1e-3.
- F statistics agree to within 1e-2.

Disagreement is a critical bug. Either Python or R has a bug; figure out which.

## Implementation details by module

### `reduced_form.py`

Implements specification 4.1 from the pre-registration.

```python
def estimate_reduced_form(
    panel: pd.DataFrame,
    domain_id: DomainId,
    config: ReducedFormConfig,
) -> EstimateResult:
    """
    Run the primary reduced-form DiD specification for a single domain.
    
    Cluster-robust SEs at the domain level, wild-cluster bootstrap CIs.
    """
```

Use `linearmodels` for the OLS fit. Use a hand-rolled wild-cluster bootstrap (1000 iterations) for CI computation; the standard Wild bootstrap available in some packages doesn't handle our specific structure.

### `structural.py`

Given β̂ from reduced form, computes ε̂ via the structural step (4.2).

```python
def recover_elasticity(
    beta_hat: float,
    beta_distribution: np.ndarray,    # bootstrap or simulated distribution
    calibration: CalibrationConfig,
) -> StructuralResult:
    """
    Compute ε̂ = β̂ / [Δlog(MB)/Δκ].
    
    Returns ε̂ point estimate and CI propagated from beta_distribution.
    Sensitivity table over the calibration range.
    """
```

The denominator `Δlog(MB)/Δκ` is computed analytically from the AKO model's first-order condition under the calibration. The math:

```
MB(e, X, τ_A) = ∆_X · G(X) · λ_I · g(σ⁻² + λ_I·e + τ_A)

where g(τ) = ϕ(√τ) / √τ and G(τ) = 2Φ(√τ) − 1

∂log(MB)/∂τ_A = g'(τ) / g(τ) at τ = σ⁻² + λ_I·e + τ_A

Using g'(τ)/g(τ) = -1/2 · (1 + 1/τ),

∂log(MB)/∂τ_A = -1/2 · (1 + 1/(σ⁻² + λ_I·e + τ_A))
```

The κ index maps to τ_A linearly under the pre-registered calibration. The exact formula and its sensitivity bounds are in `docs/methodology/identification.md` §4.

### `iv.py`

Instrumental variables specification (4.3). Uses `linearmodels.iv.IV2SLS`.

Critical: refuse to report ε̂ if the Kleibergen-Paap rk Wald F statistic is below 10. Return an `EstimateResult` with `epsilon_hat=None` and `notes="Weak instruments: F = X.X < 10"`.

### `synthetic_control.py`

Uses `pysyncon` package. Donor pool selection per pre-registration §4.4. Permutation inference for significance.

Returns the average treatment effect over the post-shock period as ε̂ via the structural step.

### `robustness.py`

Wraps the eight pre-registered robustness checks into a single function:

```python
def run_robustness_suite(
    domain_id: DomainId,
    primary_estimate: EstimateResult,
    panel: pd.DataFrame,
    config: RobustnessConfig,
) -> RobustnessReport:
    """
    Runs all eight pre-registered robustness checks and returns a structured report.
    
    Each check produces its own EstimateResult; the report aggregates them with
    a pass/fail status per check.
    """
```

Specific checks:
1. Placebo on pre-AI period (1000 random treatment dates).
2. Alternative effort proxies.
3. Alternative capability components.
4. Donut DiD.
5. Pre-trends test.
6. Calibration sensitivity (six values per pre-reg).
7. Domain leave-one-out.
8. Aggregation level comparison (where applicable).

Each check has a pass/fail rule. Failing checks are loud, not hidden.

### `run_estimate.py`

The orchestrator. Loads data, runs all specs and robustness, writes results to MLflow and PostgreSQL.

```bash
python -m analytics.elasticity.run_estimate \
    --domain swe \
    --as-of 2026-04-01 \
    --pre-registration v1.0 \
    --output-mlflow keo-prod \
    --output-table mart_estimates
```

Idempotent: re-running with the same config writes to the same `estimate_id`.

## Testing

### Unit tests

Every public function has unit tests against fixed numerical fixtures. Use `pytest.approx` with absolute tolerance 1e-4 for point estimates.

### Property-based tests

For estimators, test invariants:
- Doubling the sample size doesn't change point estimates by more than O(1/√n).
- Setting `kappa` to constant gives ε̂ ≈ 0 (no variation, no identification).
- Reversing time should give the same magnitude estimate (with sign flipped) for symmetric specifications.

Use Hypothesis for these.

### Numerical regression tests

For each estimator, commit a "golden" output for a known fixture. CI compares new outputs to golden values. Updating goldens requires explicit review (it changes the official numbers).

### Cross-language tests

CI runs Python and R versions of every estimator on the same fixture and asserts agreement.

### Integration tests

End-to-end run on a single domain with a small fixture (a few hundred observations). Verifies that the full pipeline produces an EstimateResult with all fields populated.

## Reproducibility hooks

Every estimate run produces a "reproduction bundle" written to S3:

```
keo-artifacts/reproductions/<estimate_id>/
├── manifest.json           # estimate metadata
├── code-sha.txt            # git SHA of analytics/
├── data-version.json       # DVC pointers for inputs
├── config.json             # full config used
├── container-digest.txt    # docker image used
├── reproduce.sh            # one-command reproduction
└── expected-outputs.json   # what the result should be
```

`make reproduce ESTIMATE_ID=...` pulls this bundle, builds the container, runs the analysis, and verifies outputs match `expected-outputs.json` to numerical tolerance.

## What you must NOT do

- Do not add a new specification without an amendment to pre-registration.
- Do not "tune" specifications based on results.
- Do not silently drop observations. Every dropped observation is logged and reported.
- Do not silently impute missing data.
- Do not use specification-mining shortcuts (e.g., picking the spec with the most "significant" result).
- Do not commit golden outputs without explicit PI sign-off — they're the official numbers.
- Do not assume your reading of the math is right. Cross-check with the econometrician.

## Hand-off

Before merging an estimation PR:
1. All unit, property, and cross-language tests pass.
2. Numerical regression test passes against committed goldens (or PI has approved updating goldens).
3. Independent reviewer (econometrician) has reviewed the math.
4. Reproduction bundle generated and tested.
5. MLflow run exists with all expected artifacts.

Then merge.
