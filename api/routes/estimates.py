"""Estimate routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..models.domain import DomainId
from ..models.estimate import EstimateRecord
from ..services.domain_service import DomainService
from ._deps import get_domain_service

router = APIRouter()


@router.get(
    "/domains/{domain_id}/estimates",
    response_model=list[EstimateRecord],
    summary="All estimates for a domain (specifications + robustness)",
)
def estimates_for_domain(
    domain_id: DomainId,
    svc: DomainService = Depends(get_domain_service),
) -> list[EstimateRecord]:
    return svc.estimates_for_domain(domain_id)


@router.get(
    "/estimates/{estimate_id}",
    response_model=EstimateRecord,
    summary="Single estimate by deterministic ID",
)
def get_estimate(
    estimate_id: str,
    svc: DomainService = Depends(get_domain_service),
) -> EstimateRecord:
    rec = svc.get_estimate(estimate_id)
    if rec is None:
        raise HTTPException(404, f"Unknown estimate {estimate_id}")
    return rec
