"""Common response shapes."""
from __future__ import annotations

from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict

T = TypeVar("T")


class HealthResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    status: str
    version: str
    environment: str
    database_reachable: bool


class ErrorResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    error: str
    message: str
    request_id: str | None = None


class PaginatedResponse(BaseModel, Generic[T]):
    model_config = ConfigDict(frozen=True)

    items: list[T]
    total: int
    page: int
    page_size: int
