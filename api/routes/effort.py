"""Effort time-series routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..models.domain import DomainId
from ..models.timeseries import AIRollout, EffortPoint
from ..services.domain_service import DomainService
from ._deps import get_domain_service

router = APIRouter()


@router.get(
    "/domains/{domain_id}/effort",
    response_model=list[EffortPoint],
    summary="Monthly effort time series for one domain",
)
def effort_series(
    domain_id: DomainId,
    svc: DomainService = Depends(get_domain_service),
) -> list[EffortPoint]:
    series = svc.effort_series(domain_id)
    if not series:
        raise HTTPException(404, f"No effort series for {domain_id}")
    return series


@router.get(
    "/rollouts",
    response_model=list[AIRollout],
    summary="Known AI rollout dates used as DiD events",
)
def list_rollouts(svc: DomainService = Depends(get_domain_service)) -> list[AIRollout]:
    return svc.ai_rollouts()
