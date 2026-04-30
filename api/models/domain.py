"""Domain response models."""
from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict

DomainId = Literal["swe", "math", "stats", "med", "law", "acad", "enc", "cs"]


class DomainSummary(BaseModel):
    model_config = ConfigDict(frozen=True)

    domain_id: DomainId
    name: str
    primary_effort_proxy: str
    capability_anchor: str
    sort_order: int

    epsilon_hat: float | None = None
    epsilon_ci_lower: float | None = None
    epsilon_ci_upper: float | None = None
    above_threshold: bool = False
    threshold: float = 4.0
    latest_estimate_id: str | None = None
    latest_estimate_at: str | None = None
    data_provenance: Literal["synthetic", "real"] = "synthetic"


class DomainDetail(DomainSummary):
    description: str
    n_observations: int = 0
    distance_from_threshold: float | None = None
