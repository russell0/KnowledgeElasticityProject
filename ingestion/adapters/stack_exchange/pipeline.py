"""Stack Exchange ingestion pipeline.

Implements the contract from `docs/prompts/09_MODULE_INGESTION_ADAPTER.md`:
idempotent, resumable, cost-aware, observability-instrumented.

Public function: `ingest(start_date, end_date, output_root, ...)`.
"""
from __future__ import annotations

import hashlib
import json
import logging
from datetime import date, datetime, timezone
from pathlib import Path
from typing import IO

from .checkpoint import Checkpoint, InMemoryCheckpoint
from .cost import estimate_from_path
from .parser import stream_posts
from .schemas import IngestionReport

log = logging.getLogger("keo.ingestion.stack_exchange")
SOURCE_NAME = "stack_exchange"


class CostBudgetExceeded(RuntimeError):
    pass


def _bucket_for(d: date) -> str:
    return f"{d.year:04d}{d.month:02d}"


def _content_hash(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ingest(
    start_date: date,
    end_date: date,
    *,
    fixture_path: Path,
    output_root: Path,
    cost_limit_usd: float = 5.0,
    resume: bool = True,
    dry_run: bool = False,
    checkpoint: Checkpoint | None = None,
) -> IngestionReport:
    """Ingest a slice of Stack Exchange data into S3-compatible storage.

    The fixture-based path (used for tests and the local-dev demo) reads
    uncompressed XML from `fixture_path`. Production replaces this with
    a 7z-aware loader that fetches the relevant quarterly dump from the
    Internet Archive.
    """
    cp = checkpoint or InMemoryCheckpoint()
    bucket = _bucket_for(start_date)
    entity = "posts"

    if resume and cp.already_done(SOURCE_NAME, entity, bucket):
        log.info("resume: %s/%s/%s already done, skipping", SOURCE_NAME, entity, bucket)
        return IngestionReport(
            source=SOURCE_NAME, entity=entity, records_ingested=0, bytes_archived=0,
            cost_usd=0.0, output_path="", started_at=datetime.now(tz=timezone.utc),
            finished_at=datetime.now(tz=timezone.utc),
        )

    cost_estimate = estimate_from_path(fixture_path)
    if cost_estimate > cost_limit_usd:
        msg = f"projected cost {cost_estimate:.4f} > limit {cost_limit_usd:.4f}"
        raise CostBudgetExceeded(msg)

    if dry_run:
        log.info("dry-run: would ingest from %s into %s", fixture_path, output_root)
        return IngestionReport(
            source=SOURCE_NAME, entity=entity, records_ingested=0, bytes_archived=0,
            cost_usd=cost_estimate, output_path=str(output_root),
            started_at=datetime.now(tz=timezone.utc),
            finished_at=datetime.now(tz=timezone.utc),
        )

    cp.mark_running(SOURCE_NAME, entity, bucket)
    output_root.mkdir(parents=True, exist_ok=True)

    started_at = datetime.now(tz=timezone.utc)
    records = 0
    quarantined = 0
    bytes_in = fixture_path.stat().st_size if fixture_path.is_file() else 0

    sha = _content_hash(fixture_path) if fixture_path.is_file() else "dir"
    out_subdir = output_root / SOURCE_NAME / entity / bucket
    out_subdir.mkdir(parents=True, exist_ok=True)
    archive_path = out_subdir / f"{sha[:16]}.ndjson"

    try:
        with archive_path.open("w") as out:
            for post in stream_posts(fixture_path):
                if start_date <= post.CreationDate.date() <= end_date:
                    out.write(post.model_dump_json(exclude_none=True) + "\n")
                    records += 1
                else:
                    quarantined += 1
        marker = out_subdir / f"_INGESTED_AT_{started_at.timestamp():.0f}"
        marker.write_text(json.dumps({
            "source": SOURCE_NAME,
            "entity": entity,
            "bucket": bucket,
            "records": records,
            "quarantined": quarantined,
            "sha256": sha,
        }))
        cp.mark_success(
            SOURCE_NAME, entity, bucket,
            n=records, path=str(archive_path),
        )
    except Exception as exc:  # noqa: BLE001
        cp.mark_failed(SOURCE_NAME, entity, bucket, error=str(exc))
        raise

    finished_at = datetime.now(tz=timezone.utc)
    return IngestionReport(
        source=SOURCE_NAME,
        entity=entity,
        records_ingested=records,
        bytes_archived=bytes_in,
        cost_usd=cost_estimate,
        output_path=str(archive_path),
        started_at=started_at,
        finished_at=finished_at,
        quarantined_records=quarantined,
    )
