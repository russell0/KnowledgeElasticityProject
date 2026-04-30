"""Parser unit tests."""
from __future__ import annotations

from pathlib import Path

import pytest

from ingestion.adapters.stack_exchange.parser import stream_posts

FIXTURE = Path(__file__).parent / "fixtures" / "posts.sample.xml"


def test_streams_all_well_formed_rows() -> None:
    posts = list(stream_posts(FIXTURE))
    assert len(posts) == 5


def test_question_vs_answer_classification() -> None:
    posts = list(stream_posts(FIXTURE))
    questions = [p for p in posts if p.PostTypeId == 1]
    answers = [p for p in posts if p.PostTypeId == 2]
    assert len(questions) == 3
    assert len(answers) == 2
    for a in answers:
        assert a.ParentId is not None


def test_dates_are_parsed() -> None:
    p = next(stream_posts(FIXTURE))
    assert p.CreationDate.year == 2018
    assert p.CreationDate.month == 1
