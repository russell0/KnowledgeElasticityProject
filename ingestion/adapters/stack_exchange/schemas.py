"""Pydantic v2 schemas for Stack Exchange entities (subset)."""
from __future__ import annotations

from datetime import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Post(BaseModel):
    model_config = ConfigDict(frozen=True)

    Id: int
    PostTypeId: Literal[1, 2, 3, 4, 5, 6, 7]  # 1=question 2=answer
    CreationDate: datetime
    Score: int = 0
    Tags: str | None = None
    AnswerCount: int = 0
    CommentCount: int = 0
    OwnerUserId: int | None = None
    ParentId: int | None = None  # only set for answers
    Body: str | None = Field(default=None, repr=False)


class IngestionReport(BaseModel):
    model_config = ConfigDict(frozen=True)

    source: str
    entity: str
    records_ingested: int
    bytes_archived: int
    cost_usd: float
    errors: int = 0
    output_path: str
    started_at: datetime
    finished_at: datetime
    quarantined_records: int = 0
