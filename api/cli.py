"""Small CLI: `python -m api.cli openapi --out docs/openapi.json`."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import click

from .main import app


@click.group()
def cli() -> None:
    """KEO API utilities."""


@cli.command()
@click.option("--out", type=click.Path(path_type=Path), default=Path("docs/openapi.json"))
def openapi(out: Path) -> None:
    """Write the OpenAPI spec to disk."""
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(app.openapi(), indent=2))
    click.echo(f"Wrote {out}")


if __name__ == "__main__":
    cli()
