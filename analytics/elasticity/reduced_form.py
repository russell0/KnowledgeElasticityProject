"""Reduced-form difference-in-differences estimator (specification §4.1).

Per-domain time-series regression:

    log(effort_t) = α + δ·t + γ_m + β·κ_t + u_t

with calendar-month fixed effects γ_m, a linear time trend δ·t, robust
HC3 standard errors, and a residual bootstrap for confidence intervals.

The regression is per-domain because (a) the structural recovery in
`structural.py` is calibrated per-domain and (b) the dashboard surfaces a
per-domain ε̂. The pooled cross-domain pooled estimate is computed
separately by `cross_domain.py` (exploratory in this version).
"""
from __future__ import annotations

import hashlib
import json
import os
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import statsmodels.api as sm

from ..types import (
    EstimateResult,
    ReducedFormConfig,
)
from .structural import recover_elasticity


def _design_matrix(panel: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, list[str]]:
    """Build design matrix X (with intercept) and outcome y = log(effort).

    Columns: [const, kappa, time_trend, month_2, ..., month_12].
    """
    months = pd.to_datetime(panel["month"])
    y = np.log(panel["effort_primary"].to_numpy())
    n = len(panel)

    kappa = panel["capability_index"].to_numpy()
    trend = np.arange(n, dtype=float)
    month_of_year = months.dt.month.to_numpy()
    month_dummies = np.zeros((n, 11), dtype=float)
    for j, m in enumerate(range(2, 13)):
        month_dummies[:, j] = (month_of_year == m).astype(float)

    X = np.column_stack(
        [
            np.ones(n),
            kappa,
            trend,
            month_dummies,
        ],
    )
    columns = ["const", "kappa", "trend", *[f"month_{m}" for m in range(2, 13)]]
    return y, X, columns


def _residual_bootstrap(
    X: np.ndarray,
    residuals: np.ndarray,
    fitted: np.ndarray,
    *,
    n_iters: int,
    seed: int,
    coef_index: int,
) -> np.ndarray:
    """Bootstrap β̂ by resampling residuals.

    For time-series data this is the textbook approach. It assumes the
    residuals are roughly iid (they are, post-conditioning on FE + trend).
    For panel data with clustering we'd use wild-cluster bootstrap.
    """
    rng = np.random.default_rng(seed)
    n = len(residuals)
    out = np.zeros(n_iters)
    XtX_inv_Xt = np.linalg.solve(X.T @ X, X.T)  # (k×n) for OLS β̂ = (X'X)^-1 X' y
    for i in range(n_iters):
        idx = rng.integers(0, n, size=n)
        y_star = fitted + residuals[idx]
        beta_star = XtX_inv_Xt @ y_star
        out[i] = beta_star[coef_index]
    return out


def estimate_reduced_form(
    panel: pd.DataFrame,
    config: ReducedFormConfig,
    *,
    input_data_hash: str,
    input_data_version: str,
    code_commit_sha: str,
    container_digest: str,
    mlflow_run_id: str = "",
    data_provenance: str = "synthetic",
) -> EstimateResult:
    """Estimate β and ε for one domain via reduced-form DiD.

    `panel` must already be filtered to a single domain.
    """
    if panel["domain_id"].nunique() != 1:
        msg = "estimate_reduced_form expects a single-domain panel."
        raise ValueError(msg)

    y, X, _columns = _design_matrix(panel)
    model = sm.OLS(y, X)
    results = model.fit(cov_type="HC3")

    coef_index = 1  # kappa
    beta_hat = float(results.params[coef_index])
    beta_se = float(results.bse[coef_index])

    fitted = results.fittedvalues
    residuals = results.resid

    boot_beta = _residual_bootstrap(
        X,
        residuals,
        fitted,
        n_iters=config.n_bootstrap,
        seed=config.bootstrap_seed,
        coef_index=coef_index,
    )

    eps_hat, ci_lo, ci_hi, _eps_dist = recover_elasticity(
        beta_hat,
        calibration=config.calibration,
        beta_distribution=boot_beta,
    )

    config_payload = config.model_dump()
    config_hash = hashlib.sha256(
        json.dumps(config_payload, sort_keys=True, default=str).encode(),
    ).hexdigest()

    n_obs = int(len(panel))
    estimate_id = _make_estimate_id(
        config.domain_id,
        config.pre_registration_version,
        input_data_hash,
        config_hash,
    )

    notes = ""
    if config.use_secondary_proxy is not None:
        notes = f"Robustness: secondary proxy {config.use_secondary_proxy!r}."

    return EstimateResult(
        estimate_id=estimate_id,
        domain_id=config.domain_id,
        specification_id="reduced_form_did_v1",
        beta_hat=beta_hat,
        beta_se=beta_se,
        epsilon_hat=eps_hat,
        epsilon_ci_lower=ci_lo,
        epsilon_ci_upper=ci_hi,
        bootstrap_distribution=boot_beta.tolist(),
        n_observations=n_obs,
        n_clusters=1,  # single-domain time-series
        n_periods=n_obs,
        f_statistic=None,
        placebo_pvalue=None,
        input_data_hash=input_data_hash,
        input_data_version=input_data_version,
        code_commit_sha=code_commit_sha,
        config_hash=config_hash,
        mlflow_run_id=mlflow_run_id,
        container_digest=container_digest,
        estimated_at=datetime.now(tz=timezone.utc),
        estimator_name="reduced_form_did_v1",
        notes=notes,
        data_provenance=data_provenance,  # type: ignore[arg-type]
    )


def _make_estimate_id(
    domain_id: str,
    pre_registration_version: str,
    input_data_hash: str,
    config_hash: str,
) -> str:
    """Deterministic estimate_id from inputs.

    Format: keo-<domain>-<pre_reg>-<short_hash>.
    """
    salt = os.environ.get("KEO_ESTIMATE_ID_SALT", "")
    h = hashlib.sha256(
        f"{domain_id}|{pre_registration_version}|{input_data_hash}|{config_hash}|{salt}".encode(),
    ).hexdigest()[:10]
    return f"keo-{domain_id}-{pre_registration_version.replace('.', '')}-{h}"
