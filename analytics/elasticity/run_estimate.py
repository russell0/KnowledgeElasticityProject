"""Orchestrator for a single-domain estimation run.

Runs the primary reduced-form specification, the IV specification, and the
robustness suite, then writes results to DuckDB `obs.mart_estimates` and
to MLflow.

CLI:

    python -m analytics.elasticity.run_estimate \\
        --domain swe --as-of 2026-04-01 --pre-registration v1.0
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import duckdb

from ..effort_proxies import load_effort_panel
from ..reproducibility.mlflow_config import (
    log_estimate_to_mlflow,
    set_default_tracking_uri,
)
from ..types import (
    DomainId,
    EstimateResult,
    IVConfig,
    ReducedFormConfig,
    RobustnessConfig,
)
from .iv import estimate_iv
from .reduced_form import estimate_reduced_form
from .robustness import run_robustness_suite


def _git_sha() -> str:
    try:
        return subprocess.check_output(
            ["git", "rev-parse", "HEAD"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).strip()
    except (subprocess.CalledProcessError, FileNotFoundError):
        return "unknown"


def _container_digest() -> str:
    return Path("/etc/keo-container-digest").read_text().strip() if Path(
        "/etc/keo-container-digest",
    ).exists() else "local"


def _data_hash(db_path: Path, domain_id: str) -> str:
    con = duckdb.connect(str(db_path), read_only=True)
    rows = con.execute(
        """
        SELECT month, effort_primary, capability_index
        FROM obs.mart_monthly_panel
        WHERE domain_id = ?
        ORDER BY month
        """,
        [domain_id],
    ).fetchall()
    con.close()
    s = json.dumps(rows, sort_keys=True, default=str).encode()
    return hashlib.sha256(s).hexdigest()


def _persist_estimate(estimate: EstimateResult, db_path: Path) -> None:
    con = duckdb.connect(str(db_path))
    con.execute(
        """
        INSERT OR REPLACE INTO obs.mart_estimates VALUES (
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?,
            ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?
        )
        """,
        [
            estimate.estimate_id,
            estimate.domain_id,
            estimate.specification_id,
            estimate.beta_hat,
            estimate.beta_se,
            estimate.epsilon_hat if estimate.epsilon_hat is not None else 0.0,
            estimate.epsilon_ci_lower if estimate.epsilon_ci_lower is not None else 0.0,
            estimate.epsilon_ci_upper if estimate.epsilon_ci_upper is not None else 0.0,
            estimate.n_observations,
            estimate.n_clusters,
            estimate.n_periods,
            estimate.f_statistic,
            estimate.placebo_pvalue,
            estimate.input_data_hash,
            estimate.input_data_version,
            estimate.code_commit_sha,
            estimate.config_hash,
            estimate.mlflow_run_id,
            estimate.container_digest,
            estimate.estimated_at,
            estimate.estimator_name,
            estimate.notes,
            None,  # bootstrap_distribution_path — written separately if needed
            estimate.data_provenance,
        ],
    )
    con.close()


def run_for_domain(
    domain_id: DomainId,
    *,
    as_of: str,
    pre_registration_version: str,
    db_path: Path,
    artifacts_dir: Path,
) -> dict[str, EstimateResult]:
    set_default_tracking_uri()
    panel = load_effort_panel(domain_id, db_path=db_path)
    data_hash = _data_hash(db_path, domain_id)
    code_sha = _git_sha()
    container = _container_digest()

    rf_cfg = ReducedFormConfig(
        domain_id=domain_id,
        pre_registration_version=pre_registration_version,
    )
    primary = estimate_reduced_form(
        panel,
        rf_cfg,
        input_data_hash=data_hash,
        input_data_version=as_of,
        code_commit_sha=code_sha,
        container_digest=container,
    )
    primary = log_estimate_to_mlflow(primary, run_name=f"{domain_id}-reduced-form")
    _persist_estimate(primary, db_path)

    iv_cfg = IVConfig(domain_id=domain_id, pre_registration_version=pre_registration_version)
    iv = estimate_iv(
        panel,
        iv_cfg,
        input_data_hash=data_hash,
        input_data_version=as_of,
        code_commit_sha=code_sha,
        container_digest=container,
    )
    iv = log_estimate_to_mlflow(iv, run_name=f"{domain_id}-iv")
    _persist_estimate(iv, db_path)

    rob_cfg = RobustnessConfig(domain_id=domain_id, n_placebo_iterations=50)  # quick for demo
    report = run_robustness_suite(primary, panel, rob_cfg, db_path=db_path)

    artifacts_dir.mkdir(parents=True, exist_ok=True)
    (artifacts_dir / f"{primary.estimate_id}.report.json").write_text(report.model_dump_json(indent=2))

    return {"reduced_form": primary, "iv": iv}


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--domain", required=True)
    p.add_argument("--as-of", required=True)
    p.add_argument("--pre-registration", default="v1.0")
    p.add_argument("--db", type=Path, default=Path("data/keo.duckdb"))
    p.add_argument("--artifacts", type=Path, default=Path("data/artifacts"))
    p.add_argument("--estimate-id")
    p.add_argument("--rerun", action="store_true")
    args = p.parse_args()

    estimates = run_for_domain(
        args.domain,
        as_of=args.as_of,
        pre_registration_version=args.pre_registration,
        db_path=args.db,
        artifacts_dir=args.artifacts,
    )
    for kind, est in estimates.items():
        print(f"{kind}: estimate_id={est.estimate_id}  ε̂={est.epsilon_hat}  "
              f"CI=[{est.epsilon_ci_lower}, {est.epsilon_ci_upper}]")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
