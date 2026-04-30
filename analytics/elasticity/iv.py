"""Instrumental-variables specification (§4.3).

We instrument κ with the technical-frontier capability index: the
benchmark-component-only series. This isolates capability-driven
variation from selection-driven adoption.

Returns an `EstimateResult`; if the Kleibergen-Paap (proxied here by the
first-stage F) is below threshold, ε̂ is set to None and notes record
"Weak instruments".
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd
import statsmodels.api as sm

from ..types import EstimateResult, IVConfig
from .reduced_form import _make_estimate_id
from .structural import recover_elasticity


def _build_matrices(panel: pd.DataFrame) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    months = pd.to_datetime(panel["month"])
    y = np.log(panel["effort_primary"].to_numpy())
    kappa = panel["capability_index"].to_numpy()
    z = panel["capability_benchmark"].to_numpy()  # frontier capability instrument

    n = len(panel)
    trend = np.arange(n, dtype=float)
    month_of_year = months.dt.month.to_numpy()
    md = np.zeros((n, 11), dtype=float)
    for j, m in enumerate(range(2, 13)):
        md[:, j] = (month_of_year == m).astype(float)

    exog = np.column_stack([np.ones(n), trend, md])  # exogenous controls
    X1 = np.column_stack([kappa.reshape(-1, 1), exog])  # endogenous + exog
    Z = np.column_stack([z.reshape(-1, 1), exog])  # instrument + exog
    return y, X1, Z


def _first_stage_f(kappa: np.ndarray, Z: np.ndarray) -> float:
    """Robust first-stage F for the single endogenous regressor.

    Z[:, 0] is the instrument; Z[:, 1:] are exogenous controls.
    Run kappa on Z (full), F on the instrument coefficient using HC3.
    """
    res = sm.OLS(kappa, Z).fit(cov_type="HC3")
    # F-stat for the single instrument coefficient = (t-stat)^2 under HC3
    t = float(res.tvalues[0])
    return t * t


def estimate_iv(
    panel: pd.DataFrame,
    config: IVConfig,
    *,
    input_data_hash: str,
    input_data_version: str,
    code_commit_sha: str,
    container_digest: str,
    mlflow_run_id: str = "",
    data_provenance: str = "synthetic",
) -> EstimateResult:
    if panel["domain_id"].nunique() != 1:
        msg = "estimate_iv expects a single-domain panel."
        raise ValueError(msg)

    y, X1, Z = _build_matrices(panel)
    kappa = X1[:, 0]
    f_stat = _first_stage_f(kappa, Z)

    notes = ""
    weak = f_stat < config.weak_instrument_threshold

    # Fit 2SLS by hand: κ̂ = Z(Z'Z)^-1 Z' κ, then β̂ from OLS of y on (κ̂, exog).
    proj = Z @ np.linalg.solve(Z.T @ Z, Z.T)
    kappa_hat = proj @ kappa
    X_hat = X1.copy()
    X_hat[:, 0] = kappa_hat
    res2 = sm.OLS(y, X_hat).fit(cov_type="HC3")
    beta_hat = float(res2.params[0])
    beta_se = float(res2.bse[0])

    rng = np.random.default_rng(config.bootstrap_seed)
    n = len(panel)
    boot = np.zeros(config.n_bootstrap)
    for i in range(config.n_bootstrap):
        idx = rng.integers(0, n, size=n)
        try:
            Zb = Z[idx]
            X1b = X1[idx]
            yb = y[idx]
            projb = Zb @ np.linalg.solve(Zb.T @ Zb, Zb.T)
            kappa_hatb = projb @ X1b[:, 0]
            Xb = X1b.copy()
            Xb[:, 0] = kappa_hatb
            beta_b = float(np.linalg.solve(Xb.T @ Xb, Xb.T @ yb)[0])
            boot[i] = beta_b
        except np.linalg.LinAlgError:
            boot[i] = np.nan
    boot = boot[~np.isnan(boot)]

    if weak:
        eps_hat = None
        ci_lo = None
        ci_hi = None
        notes = f"Weak instruments: F = {f_stat:.2f} < {config.weak_instrument_threshold}."
    else:
        eps_hat, ci_lo, ci_hi, _ = recover_elasticity(
            beta_hat,
            calibration=config.calibration,
            beta_distribution=boot,
        )

    config_hash = hashlib.sha256(
        json.dumps(config.model_dump(), sort_keys=True, default=str).encode(),
    ).hexdigest()

    estimate_id = _make_estimate_id(
        config.domain_id,
        config.pre_registration_version + "-iv",
        input_data_hash,
        config_hash,
    )

    return EstimateResult(
        estimate_id=estimate_id,
        domain_id=config.domain_id,
        specification_id="iv_2sls_v1",
        beta_hat=beta_hat,
        beta_se=beta_se,
        epsilon_hat=eps_hat,
        epsilon_ci_lower=ci_lo,
        epsilon_ci_upper=ci_hi,
        bootstrap_distribution=boot.tolist(),
        n_observations=n,
        n_clusters=1,
        n_periods=n,
        f_statistic=f_stat,
        placebo_pvalue=None,
        input_data_hash=input_data_hash,
        input_data_version=input_data_version,
        code_commit_sha=code_commit_sha,
        config_hash=config_hash,
        mlflow_run_id=mlflow_run_id,
        container_digest=container_digest,
        estimated_at=datetime.now(tz=timezone.utc),
        estimator_name="iv_2sls_v1",
        notes=notes,
        data_provenance=data_provenance,  # type: ignore[arg-type]
    )
