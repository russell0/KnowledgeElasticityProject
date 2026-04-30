"""Domain routes."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..models.domain import DomainDetail, DomainId, DomainSummary
from ..services.domain_service import DomainService
from ._deps import get_domain_service

router = APIRouter()


@router.get(
    "/domains",
    response_model=list[DomainSummary],
    summary="List all domains with their latest ε̂ estimates",
)
def list_domains(svc: DomainService = Depends(get_domain_service)) -> list[DomainSummary]:
    return svc.list_domains()


@router.get(
    "/domains/{domain_id}",
    response_model=DomainDetail,
    summary="Detail for a single domain",
)
def get_domain(
    domain_id: DomainId,
    svc: DomainService = Depends(get_domain_service),
) -> DomainDetail:
    detail = svc.get_domain(domain_id)
    if detail is None:
        raise HTTPException(status_code=404, detail=f"Unknown domain '{domain_id}'.")
    return detail
