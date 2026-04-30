"""Standardized MLflow integration for estimate runs."""
from __future__ import annotations

import os
from pathlib import Path

from ..types import EstimateResult


def set_default_tracking_uri() -> None:
    """Default MLflow tracking URI to a local directory if unset."""
    if "MLFLOW_TRACKING_URI" not in os.environ:
        path = Path("data/mlruns").resolve()
        path.mkdir(parents=True, exist_ok=True)
        os.environ["MLFLOW_TRACKING_URI"] = path.as_uri()


def log_estimate_to_mlflow(estimate: EstimateResult, *, run_name: str) -> EstimateResult:
    """Log an estimate to MLflow and return a copy with mlflow_run_id set.

    MLflow is optional. If the package isn't installed we no-op, returning
    the estimate unchanged with an empty mlflow_run_id. Real prod runs
    include MLflow as a hard dependency.
    """
    try:
        import mlflow  # noqa: PLC0415
    except ImportError:
        return estimate

    set_default_tracking_uri()
    with mlflow.start_run(run_name=run_name) as run:
        mlflow.log_params(
            {
                "domain_id": estimate.domain_id,
                "specification_id": estimate.specification_id,
                "estimator_name": estimate.estimator_name,
            },
        )
        mlflow.log_metric("beta_hat", estimate.beta_hat)
        mlflow.log_metric("beta_se", estimate.beta_se)
        if estimate.epsilon_hat is not None:
            mlflow.log_metric("epsilon_hat", estimate.epsilon_hat)
        if estimate.epsilon_ci_lower is not None:
            mlflow.log_metric("epsilon_ci_lower", estimate.epsilon_ci_lower)
        if estimate.epsilon_ci_upper is not None:
            mlflow.log_metric("epsilon_ci_upper", estimate.epsilon_ci_upper)
        if estimate.f_statistic is not None:
            mlflow.log_metric("f_statistic", estimate.f_statistic)
        mlflow.set_tag("domain_id", estimate.domain_id)
        mlflow.set_tag("specification_id", estimate.specification_id)
        mlflow.set_tag("data_provenance", estimate.data_provenance)
        mlflow.set_tag("input_data_hash", estimate.input_data_hash)
        mlflow.set_tag("code_commit_sha", estimate.code_commit_sha)
        return estimate.model_copy(update={"mlflow_run_id": run.info.run_id})
