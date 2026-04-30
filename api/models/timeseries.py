"""Time-series response models."""
from __future__ import annotations

from datetime import date

from pydantic import BaseModel, ConfigDict


class EffortPoint(BaseModel):
    model_config = ConfigDict(frozen=True)

    month: date
    effort_primary: float
    effort_indexed: float
    is_post_ai: bool


class CapabilityPoint(BaseModel):
    model_config = ConfigDict(frozen=True)

    month: date
    capability_index: float
    capability_benchmark: float
    capability_adoption: float
    capability_expert: float


class AIRollout(BaseModel):
    model_config = ConfigDict(frozen=True)

    rollout_date: date
    rollout_name: str
