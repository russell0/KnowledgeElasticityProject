"""Smoke tests on the synthetic data generator."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

from scripts.generate_synthetic_data import DOMAINS, GeneratorConfig, generate


def test_generator_is_deterministic(tmp_path: Path) -> None:
    cfg1 = GeneratorConfig(out_dir=tmp_path / "a", seed=42)
    cfg2 = GeneratorConfig(out_dir=tmp_path / "b", seed=42)
    artifacts1 = generate(cfg1)
    artifacts2 = generate(cfg2)
    assert artifacts1 == artifacts2


def test_panel_shape(tmp_path: Path) -> None:
    cfg = GeneratorConfig(out_dir=tmp_path)
    generate(cfg)
    panel = pd.read_parquet(tmp_path / "panel.parquet")
    assert set(panel["domain_id"].unique()) == set(DOMAINS)
    counts = panel.groupby("domain_id").size()
    assert counts.nunique() == 1, "all domains must have the same number of months"


def test_capability_index_in_range(tmp_path: Path) -> None:
    cfg = GeneratorConfig(out_dir=tmp_path)
    generate(cfg)
    panel = pd.read_parquet(tmp_path / "panel.parquet")
    assert (panel["capability_index"] >= 0).all()
    assert (panel["capability_index"] <= 1).all()


def test_manifest_marks_synthetic(tmp_path: Path) -> None:
    cfg = GeneratorConfig(out_dir=tmp_path)
    generate(cfg)
    manifest = json.loads((tmp_path / "manifest.json").read_text())
    assert manifest["data_provenance"] == "synthetic"
