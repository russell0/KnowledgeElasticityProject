"""Estimate response models."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict


class ProvenanceInfo(BaseModel):
    model_config = ConfigDict(frozen=True)

    input_data_hash: str
    input_data_version: str
    code_commit_sha: str
    config_hash: str
    mlflow_run_id: str
    container_digest: str
    data_provenance: Literal["synthetic", "real"]


class EstimateRecord(BaseModel):
    model_config = ConfigDict(frozen=True)

    estimate_id: str
    domain_id: str
    specification_id: str
    estimator_name: str

    beta_hat: float
    beta_se: float
    epsilon_hat: float | None
    epsilon_ci_lower: float | None
    epsilon_ci_upper: float | None
    n_observations: int
    n_clusters: int
    n_periods: int
    f_statistic: float | None = None
    placebo_pvalue: float | None = None

    estimated_at: datetime
    notes: str = ""

    provenance: ProvenanceInfo
