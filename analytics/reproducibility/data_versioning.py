"""DVC integration helpers."""
from __future__ import annotations

import json
import subprocess
from pathlib import Path


def dvc_status(repo_root: Path = Path(".")) -> dict[str, str]:
    """Return a dict of dvc-tracked file → md5 if DVC is installed.

    No-ops gracefully if DVC isn't on PATH. The local-dev demo doesn't
    require DVC; production deployments do.
    """
    if not (repo_root / ".dvc").exists():
        return {}
    try:
        out = subprocess.check_output(
            ["dvc", "status", "--json"],
            cwd=repo_root,
            text=True,
            stderr=subprocess.DEVNULL,
        )
        return json.loads(out) if out else {}
    except (FileNotFoundError, subprocess.CalledProcessError):
        return {}
