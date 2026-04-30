"""Cost estimation for Stack Exchange ingestion.

Stack Exchange dumps are free; the only "cost" is S3 PUT/GET pricing for
archival to our raw bucket. We estimate ~$0.005/GB-month plus tiny
request costs.
"""
from __future__ import annotations

from pathlib import Path


def estimate_cost_usd(input_bytes: int, *, archive_to_s3: bool = True) -> float:
    if not archive_to_s3:
        return 0.0
    gb = input_bytes / (1024**3)
    storage_per_month = 0.023 * gb  # S3 Standard
    request_cost = 0.005 * max(1, gb)  # PUT/GET aggregated
    return round(storage_per_month + request_cost, 4)


def estimate_from_path(path: Path) -> float:
    if path.is_dir():
        size = sum(p.stat().st_size for p in path.rglob("*") if p.is_file())
    elif path.exists():
        size = path.stat().st_size
    else:
        size = 0
    return estimate_cost_usd(size)
