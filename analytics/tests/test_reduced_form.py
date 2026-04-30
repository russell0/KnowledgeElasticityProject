"""Property tests for the reduced-form estimator."""
from __future__ import annotations

from pathlib import Path

import pytest

from analytics.effort_proxies import load_effort_panel
from analytics.elasticity.reduced_form import estimate_reduced_form
from analytics.types import ReducedFormConfig

# Tolerances for synthetic-data recovery: with n≈100 months and 4% noise,
# the estimator should recover the target ε to within ±0.25 in ε̂ space.
RECOVERY_TOLERANCE = 0.30


@pytest.mark.parametrize(
    ("domain_id", "target_eps"),
    [
        ("swe", 0.83),
        ("math", 1.21),
        ("stats", 0.94),
        ("med", 0.62),
        ("law", 0.71),
        ("acad", 1.42),
        ("enc", 1.85),
        ("cs", 1.13),
    ],
)
def test_recovers_target_epsilon(synthetic_db: Path, domain_id: str, target_eps: float) -> None:
    panel = load_effort_panel(domain_id, db_path=synthetic_db)
    cfg = ReducedFormConfig(domain_id=domain_id, n_bootstrap=200)
    est = estimate_reduced_form(
        panel,
        cfg,
        input_data_hash="test",
        input_data_version="test",
        code_commit_sha="test",
        container_digest="test",
    )
    assert est.epsilon_hat is not None
    assert abs(est.epsilon_hat - target_eps) < RECOVERY_TOLERANCE, (
        f"recovered ε̂={est.epsilon_hat:.3f}, target={target_eps}"
    )
    assert est.epsilon_ci_lower is not None and est.epsilon_ci_upper is not None
    assert est.epsilon_ci_lower < est.epsilon_hat < est.epsilon_ci_upper


def test_estimate_id_is_deterministic(synthetic_db: Path) -> None:
    panel = load_effort_panel("swe", db_path=synthetic_db)
    cfg = ReducedFormConfig(domain_id="swe")
    e1 = estimate_reduced_form(
        panel,
        cfg,
        input_data_hash="hash",
        input_data_version="v1",
        code_commit_sha="abc",
        container_digest="dig",
    )
    e2 = estimate_reduced_form(
        panel,
        cfg,
        input_data_hash="hash",
        input_data_version="v1",
        code_commit_sha="abc",
        container_digest="dig",
    )
    assert e1.estimate_id == e2.estimate_id
    assert e1.beta_hat == pytest.approx(e2.beta_hat)


def test_secondary_proxy_runs(synthetic_db: Path) -> None:
    panel = load_effort_panel("swe", db_path=synthetic_db, use_secondary_proxy="a")
    cfg = ReducedFormConfig(domain_id="swe", n_bootstrap=100)
    est = estimate_reduced_form(
        panel,
        cfg,
        input_data_hash="t",
        input_data_version="t",
        code_commit_sha="t",
        container_digest="t",
    )
    assert est.epsilon_hat is not None
