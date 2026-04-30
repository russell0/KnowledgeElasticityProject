"""Shared route dependencies."""
from __future__ import annotations

from fastapi import Depends

from ..config import Settings
from ..deps.db import get_duckdb
from ..repositories.domain_repo import DomainRepository
from ..repositories.estimate_repo import EstimateRepository
from ..repositories.panel_repo import PanelRepository
from ..services.domain_service import DomainService


def get_settings() -> Settings:
    return Settings()


def get_domain_service(settings: Settings = Depends(get_settings)) -> DomainService:
    con = get_duckdb(settings)
    return DomainService(
        domains=DomainRepository(con),
        estimates=EstimateRepository(con),
        panel=PanelRepository(con),
    )
