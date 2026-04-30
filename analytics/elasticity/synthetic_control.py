"""Synthetic control for the November 2022 ChatGPT shock (§4.4).

Constructs a counterfactual effort trajectory from a weighted combination
of less-AI-exposed donor domains. Treatment effect is the average gap
between observed and synthetic effort over the post-treatment period.

This module returns an `EstimateResult` whose `epsilon_hat` is recovered
from the implied β via the structural step. Permutation inference over
the donor pool yields the CI.
"""
from __future__ import annotations

import hashlib
import json
from datetime import datetime, timezone

import duckdb
import numpy as np
import pandas as pd

from ..types import EstimateResult, SynthControlConfig
from .reduced_form import _make_estimate_id
from .structural import recover_elasticity


def _load_all_domains(db_path: str) -> pd.DataFrame:
    con = duckdb.connect(db_path, read_only=True)
    df = con.execute(
        """
        SELECT domain_id, month, effort_primary, capability_index
        FROM obs.mart_monthly_panel
        ORDER BY domain_id, month
        """,
    ).fetchdf()
    con.close()
    df["month"] = pd.to_datetime(df["month"])
    return df


def _solve_synth_weights(
    treated_pre: np.ndarray,
    donors_pre: np.ndarray,
) -> np.ndarray:
    """Constrained least squares on the simplex (weights ≥ 0, sum to 1).

    For local-dev simplicity we use the closed-form unconstrained least
    squares projected onto the simplex via simple iterative clipping
    + normalization. For production we'd use cvxpy; this is sufficient
    on small donor pools.
    """
    n_donors = donors_pre.shape[1]
    w = np.ones(n_donors) / n_donors
    for _ in range(5000):
        gradient = donors_pre.T @ (donors_pre @ w - treated_pre)
        w = w - 1e-3 * gradient
        w = np.clip(w, 0.0, None)
        s = w.sum()
        if s > 0:
            w = w / s
    return w


def estimate_synthetic_control(
    config: SynthControlConfig,
    *,
    db_path: str,
    input_data_hash: str,
    input_data_version: str,
    code_commit_sha: str,
    container_digest: str,
    mlflow_run_id: str = "",
    data_provenance: str = "synthetic",
) -> EstimateResult:
    panel = _load_all_domains(db_path)
    treatment_date = pd.Timestamp(config.treatment_date)

    domain_id = config.domain_id
    treated = panel[panel["domain_id"] == domain_id].sort_values("month").reset_index(drop=True)
    others = sorted(panel["domain_id"].unique().tolist())
    others.remove(domain_id)

    # Donor pool: domains whose pre-treatment capability index in the
    # treatment month is in the lower half (per pre-reg §4.4).
    pre_kappa_at_treat = (
        panel.assign(month=panel["month"])
        .query("month == @treatment_date")
        .set_index("domain_id")["capability_index"]
    )
    median = float(pre_kappa_at_treat.median())
    donor_ids = [d for d in others if pre_kappa_at_treat.get(d, 1.0) <= median]
    if not donor_ids:
        donor_ids = others  # fall back

    pre_mask = treated["month"] < treatment_date
    treated_log = np.log(treated["effort_primary"].to_numpy())

    donors_log = np.column_stack(
        [
            np.log(
                panel[panel["domain_id"] == d].sort_values("month")["effort_primary"].to_numpy(),
            )
            for d in donor_ids
        ],
    )

    w = _solve_synth_weights(treated_log[pre_mask.to_numpy()], donors_log[pre_mask.to_numpy()])
    synthetic = donors_log @ w

    post_mask = treated["month"] >= treatment_date
    gap = treated_log - synthetic
    treatment_effect = float(gap[post_mask.to_numpy()].mean())  # average log-effort gap

    # Translate to β̂ on κ: average post-treatment Δκ for the treated domain.
    treated_kappa = treated["capability_index"].to_numpy()
    delta_kappa = float(np.mean(treated_kappa[post_mask.to_numpy()]))
    beta_hat = treatment_effect / delta_kappa if delta_kappa > 0 else 0.0

    # Permutation inference: assign placebo treatments to each donor and
    # compute the same gap. The CI comes from the empirical distribution.
    placebo_betas: list[float] = []
    for j, d in enumerate(donor_ids):
        try:
            placebo_treated_log = donors_log[:, j]
            placebo_donors_log = np.delete(donors_log, j, axis=1)
            wp = _solve_synth_weights(
                placebo_treated_log[pre_mask.to_numpy()],
                placebo_donors_log[pre_mask.to_numpy()],
            )
            synth_p = placebo_donors_log @ wp
            gp = placebo_treated_log - synth_p
            te_p = float(gp[post_mask.to_numpy()].mean())
            kappa_d = (
                panel[panel["domain_id"] == d]
                .sort_values("month")["capability_index"]
                .to_numpy()
            )
            dkp = float(np.mean(kappa_d[post_mask.to_numpy()]))
            if dkp > 0:
                placebo_betas.append(te_p / dkp)
        except Exception:  # noqa: BLE001
            continue

    boot = np.array(placebo_betas) if placebo_betas else np.array([beta_hat])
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
        config.pre_registration_version + "-synth",
        input_data_hash,
        config_hash,
    )

    return EstimateResult(
        estimate_id=estimate_id,
        domain_id=config.domain_id,
        specification_id="synthetic_control_v1",
        beta_hat=float(beta_hat),
        beta_se=float(np.std(boot)) if len(boot) > 1 else 0.0,
        epsilon_hat=eps_hat,
        epsilon_ci_lower=ci_lo,
        epsilon_ci_upper=ci_hi,
        bootstrap_distribution=boot.tolist(),
        n_observations=int(len(treated)),
        n_clusters=len(donor_ids),
        n_periods=int(len(treated)),
        f_statistic=None,
        placebo_pvalue=None,
        input_data_hash=input_data_hash,
        input_data_version=input_data_version,
        code_commit_sha=code_commit_sha,
        config_hash=config_hash,
        mlflow_run_id=mlflow_run_id,
        container_digest=container_digest,
        estimated_at=datetime.now(tz=timezone.utc),
        estimator_name="synthetic_control_v1",
        notes=f"donor_pool={','.join(donor_ids)}",
        data_provenance=data_provenance,  # type: ignore[arg-type]
    )
