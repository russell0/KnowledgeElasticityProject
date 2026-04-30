"""Streaming parser for Stack Exchange `Posts.xml` dumps.

Production reads 7z-compressed XML from the Internet Archive. The local-dev
demo reads uncompressed XML from `tests/fixtures/posts.sample.xml`. Both
paths flow through the same iterator interface.
"""
from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path
from typing import IO

from lxml import etree
from pydantic import ValidationError

from .schemas import Post


def stream_posts(source: Path | IO[bytes]) -> Iterator[Post]:
    """Yield Post records from a Stack Exchange Posts.xml stream.

    Records that fail Pydantic validation are skipped silently here; the
    caller increments a quarantine counter (see `pipeline.py`). Real
    production code logs each quarantine reason.
    """
    if isinstance(source, Path):
        f: IO[bytes] = source.open("rb")
        owns = True
    else:
        f = source
        owns = False
    try:
        for _, elem in etree.iterparse(f, events=("end",), tag="row"):
            attrs = dict(elem.attrib)
            try:
                yield Post(**_coerce(attrs))
            except (ValidationError, ValueError, KeyError):
                pass
            elem.clear()
            while elem.getprevious() is not None:
                del elem.getparent()[0]
    finally:
        if owns:
            f.close()


def _coerce(attrs: dict[str, str]) -> dict:
    """Coerce XML string attributes to Pydantic-friendly types."""
    out: dict = {}
    for k, v in attrs.items():
        if k in {"Id", "PostTypeId", "Score", "AnswerCount", "CommentCount",
                 "OwnerUserId", "ParentId"}:
            out[k] = int(v) if v else None
        else:
            out[k] = v
    return out
