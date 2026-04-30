"""IV specification tests."""
from __future__ import annotations

from pathlib import Path

from analytics.effort_proxies import load_effort_panel
from analytics.elasticity.iv import estimate_iv
from analytics.types import IVConfig


def test_iv_runs_and_reports_f(synthetic_db: Path) -> None:
    panel = load_effort_panel("swe", db_path=synthetic_db)
    cfg = IVConfig(domain_id="swe", n_bootstrap=100)
    est = estimate_iv(
        panel,
        cfg,
        input_data_hash="t",
        input_data_version="t",
        code_commit_sha="t",
        container_digest="t",
    )
    assert est.f_statistic is not None
    if est.f_statistic >= 10:
        assert est.epsilon_hat is not None
    else:
        assert est.epsilon_hat is None
        assert "Weak instruments" in est.notes
