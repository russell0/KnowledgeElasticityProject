"""Capability time-series routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..models.domain import DomainId
from ..models.timeseries import CapabilityPoint
from ..services.domain_service import DomainService
from ._deps import get_domain_service

router = APIRouter()


@router.get(
    "/domains/{domain_id}/capability",
    response_model=list[CapabilityPoint],
    summary="Monthly AI capability index for one domain",
)
def capability_series(
    domain_id: DomainId,
    svc: DomainService = Depends(get_domain_service),
) -> list[CapabilityPoint]:
    series = svc.capability_series(domain_id)
    if not series:
        raise HTTPException(404, f"No capability series for {domain_id}")
    return series
