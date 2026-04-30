"""Container-digest helpers."""
from __future__ import annotations

from pathlib import Path

DIGEST_PATH = Path("/etc/keo-container-digest")


def container_digest() -> str:
    """Return the running container digest, or 'local' outside Docker."""
    if DIGEST_PATH.exists():
        return DIGEST_PATH.read_text().strip()
    return "local"
