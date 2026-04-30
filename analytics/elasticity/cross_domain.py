"""Pooled cross-domain estimation (exploratory in v0.1).

Pools all eight domains in a single regression with domain × κ
interactions, returning a per-domain β̂ and the pooled β. This is run
alongside per-domain estimates and surfaced on the `/compare` page.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import statsmodels.api as sm


def pooled_estimate(panel: pd.DataFrame) -> dict[str, float]:
    """Return {domain_id: β̂} from the pooled regression.

    log(effort_dt) = α_d + γ_t + β_d · κ_dt + u_dt
    """
    panel = panel.sort_values(["domain_id", "month"]).copy()
    domains = sorted(panel["domain_id"].unique())

    y = np.log(panel["effort_primary"].to_numpy())
    n = len(panel)

    # Domain dummies (drop first), calendar-month dummies, domain×κ.
    domain_d = pd.get_dummies(panel["domain_id"], drop_first=True).to_numpy(dtype=float)
    months = pd.to_datetime(panel["month"])
    moy = months.dt.month.to_numpy()
    moy_d = np.zeros((n, 11), dtype=float)
    for j, m in enumerate(range(2, 13)):
        moy_d[:, j] = (moy == m).astype(float)

    kappa = panel["capability_index"].to_numpy()
    interactions = np.zeros((n, len(domains)))
    for j, d in enumerate(domains):
        interactions[:, j] = (panel["domain_id"] == d).to_numpy().astype(float) * kappa

    X = np.column_stack([np.ones(n), domain_d, moy_d, interactions])
    res = sm.OLS(y, X).fit(cov_type="HC3")

    # interactions block starts after const + (k-1 domain dummies) + 11 month dummies
    offset = 1 + (len(domains) - 1) + 11
    out: dict[str, float] = {}
    for j, d in enumerate(domains):
        out[d] = float(res.params[offset + j])
    return out
