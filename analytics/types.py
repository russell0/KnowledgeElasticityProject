"""Shared types for the analytics layer.

Every estimator returns an `EstimateResult`. The frontend, API, and dbt
marts all bind to this contract.
"""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

DomainId = Literal["swe", "math", "stats", "med", "law", "acad", "enc", "cs"]
SpecId = Literal[
    "reduced_form_did_v1",
    "structural_v1",
    "iv_2sls_v1",
    "synthetic_control_v1",
    "panel_within_v1",
    "exploratory",
]
DataProvenance = Literal["synthetic", "real"]


class CalibrationConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    sigma_inv2_plus_lambda_e: float = Field(
        default=1.0,
        description=(
            "Calibration of σ⁻² + λ_I·e in the AKO model. "
            "PRE_REGISTRATION.md §4.2 default = 1.0."
        ),
        gt=0,
    )


class ReducedFormConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    pre_registration_version: str = "v1.0"
    n_bootstrap: int = 1000
    bootstrap_seed: int = 20260427
    cluster_var: str = "domain_id"
    calibration: CalibrationConfig = CalibrationConfig()
    use_secondary_proxy: str | None = None  # None=primary, 'a' or 'b' for robustness


class IVConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    pre_registration_version: str = "v1.0"
    n_bootstrap: int = 1000
    bootstrap_seed: int = 20260427
    weak_instrument_threshold: float = 10.0
    calibration: CalibrationConfig = CalibrationConfig()


class SynthControlConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    treatment_date: str = "2022-11-01"  # ChatGPT
    pre_registration_version: str = "v1.0"
    calibration: CalibrationConfig = CalibrationConfig()


class RobustnessConfig(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    n_placebo_iterations: int = 1000
    placebo_seed: int = 20260428
    donut_window_months: int = 6
    calibration_grid: tuple[float, ...] = (0.1, 0.5, 1.0, 2.0, 5.0, 10.0)


class EstimateResult(BaseModel):
    """The single object that flows downstream from estimation.

    All numeric fields are JSON-serializable (no NaN). When an estimator
    cannot produce a value (e.g., weak instruments), the field is None and
    `notes` explains why.
    """

    model_config = ConfigDict(frozen=True)

    estimate_id: str
    domain_id: DomainId
    specification_id: SpecId

    beta_hat: float
    epsilon_hat: float | None
    beta_se: float
    epsilon_ci_lower: float | None
    epsilon_ci_upper: float | None
    bootstrap_distribution: list[float] = Field(default_factory=list)

    n_observations: int
    n_clusters: int
    n_periods: int
    f_statistic: float | None = None
    placebo_pvalue: float | None = None

    input_data_hash: str
    input_data_version: str
    code_commit_sha: str
    config_hash: str
    mlflow_run_id: str
    container_digest: str

    estimated_at: datetime
    estimator_name: str
    notes: str = ""
    data_provenance: DataProvenance = "synthetic"


class RobustnessCheckOutcome(BaseModel):
    model_config = ConfigDict(frozen=True)

    name: str
    passed: bool
    summary: str
    detail: dict[str, object] = Field(default_factory=dict)


class RobustnessReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    primary_estimate_id: str
    checks: list[RobustnessCheckOutcome]

    @property
    def all_passed(self) -> bool:
        return all(c.passed for c in self.checks)
