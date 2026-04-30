"""System routes: /healthz, /readyz, /version."""
from __future__ import annotations

from fastapi import APIRouter, Depends

from .. import __version__
from ..config import Settings
from ..deps.db import get_duckdb
from ..models.common import HealthResponse
from ._deps import get_settings

router = APIRouter()


@router.get("/healthz", response_model=HealthResponse, summary="Liveness probe")
def healthz(settings: Settings = Depends(get_settings)) -> HealthResponse:
    return HealthResponse(
        status="ok",
        version=__version__,
        environment=settings.env,
        database_reachable=True,
    )


@router.get("/readyz", response_model=HealthResponse, summary="Readiness probe (DB check)")
def readyz(settings: Settings = Depends(get_settings)) -> HealthResponse:
    try:
        con = get_duckdb(settings)
        con.execute("SELECT 1").fetchone()
        ok = True
    except Exception:  # noqa: BLE001
        ok = False
    return HealthResponse(
        status="ok" if ok else "degraded",
        version=__version__,
        environment=settings.env,
        database_reachable=ok,
    )


@router.get("/api/v1/version", summary="Build metadata")
def version(settings: Settings = Depends(get_settings)) -> dict:
    return {
        "version": __version__,
        "environment": settings.env,
        "data_provenance": "synthetic",
    }
