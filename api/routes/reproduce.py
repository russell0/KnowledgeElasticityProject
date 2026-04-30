"""Reproduce route — returns the metadata needed to reproduce an estimate."""
from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from ..services.domain_service import DomainService
from ._deps import get_domain_service

router = APIRouter()


@router.get(
    "/estimates/{estimate_id}/reproduce",
    summary="Reproduction bundle metadata for an estimate",
)
def reproduce(
    estimate_id: str,
    svc: DomainService = Depends(get_domain_service),
) -> dict:
    rec = svc.get_estimate(estimate_id)
    if rec is None:
        raise HTTPException(404, f"Unknown estimate {estimate_id}")
    return {
        "estimate_id": estimate_id,
        "command": f"make reproduce ESTIMATE_ID={estimate_id}",
        "code_commit_sha": rec.provenance.code_commit_sha,
        "container_digest": rec.provenance.container_digest,
        "input_data_hash": rec.provenance.input_data_hash,
        "input_data_version": rec.provenance.input_data_version,
        "mlflow_run_id": rec.provenance.mlflow_run_id,
        "expected_outputs": {
            "beta_hat": rec.beta_hat,
            "epsilon_hat": rec.epsilon_hat,
            "epsilon_ci_lower": rec.epsilon_ci_lower,
            "epsilon_ci_upper": rec.epsilon_ci_upper,
        },
        "data_provenance": rec.provenance.data_provenance,
    }
