"""Stack Exchange data-dump adapter — the reference adapter implementation."""
from .pipeline import IngestionReport, ingest

__all__ = ["IngestionReport", "ingest"]
