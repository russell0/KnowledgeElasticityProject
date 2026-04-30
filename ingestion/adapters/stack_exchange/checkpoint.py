"""Checkpoint persistence (PostgreSQL in prod; in-memory shim for dev tests)."""
from __future__ import annotations

from datetime import datetime, timezone
from typing import Protocol


class Checkpoint(Protocol):
    def mark_running(self, source: str, entity: str, bucket: str) -> None: ...
    def mark_success(self, source: str, entity: str, bucket: str, *, n: int, path: str) -> None: ...
    def mark_failed(self, source: str, entity: str, bucket: str, *, error: str) -> None: ...
    def already_done(self, source: str, entity: str, bucket: str) -> bool: ...


class InMemoryCheckpoint:
    def __init__(self) -> None:
        self._db: dict[tuple[str, str, str], dict] = {}

    def mark_running(self, source: str, entity: str, bucket: str) -> None:
        self._db[(source, entity, bucket)] = {
            "status": "running",
            "start_time": datetime.now(tz=timezone.utc),
        }

    def mark_success(self, source: str, entity: str, bucket: str, *, n: int, path: str) -> None:
        rec = self._db.setdefault((source, entity, bucket), {})
        rec.update(
            status="success",
            end_time=datetime.now(tz=timezone.utc),
            records_count=n,
            output_path=path,
        )

    def mark_failed(self, source: str, entity: str, bucket: str, *, error: str) -> None:
        rec = self._db.setdefault((source, entity, bucket), {})
        rec.update(
            status="failed",
            end_time=datetime.now(tz=timezone.utc),
            error_message=error,
        )

    def already_done(self, source: str, entity: str, bucket: str) -> bool:
        rec = self._db.get((source, entity, bucket))
        return rec is not None and rec.get("status") == "success"
