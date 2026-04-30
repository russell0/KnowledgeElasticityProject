# Technical Manual — printed deliverables

Three files, all generated from `docs/TECHNICAL_MANUAL.md`:

| File | Size | Notes |
|------|------|-------|
| `Technical_Manual.md` | ~71 KB | Augmented markdown with figure embeds + YAML metadata |
| `Technical_Manual.docx` | ~1.0 MB | Word document with TOC and 9 figures |
| `Technical_Manual.pdf` | ~1.0 MB | LibreOffice-rendered PDF, 45 pages |

## Rebuild

```bash
bash scripts/build_manual.sh
```

The script does four steps:

1. `python scripts/build_manual_figures.py` — generates 10 figures into
   `docs/manual/figures/` using matplotlib. Deterministic from a fixed seed.
2. `python scripts/compose_manual_markdown.py` — reads the source manual
   and inserts figure references at known anchors.
3. `pandoc … --from=markdown … --toc --number-sections` — renders to
   `Technical_Manual.docx`.
4. `soffice --headless --convert-to pdf` — renders the docx to PDF.

## Figures

| # | File | Section |
|---|------|---------|
| 1 | `fig01_architecture.png` | §3 System architecture |
| 2 | `fig02_palette.png` | §5 The eight domains |
| 3 | `fig03_ako_model.png` | §7 The math |
| 4 | `fig04_capability_swe.png` | §15 Synthetic data |
| 5 | `fig05_effort_swe.png` | §15 Synthetic data |
| 6 | `fig06_recovery.png` | §15 Synthetic data |
| 7 | `fig07_reproducibility.png` | §16 Reproducibility contract |
| 8 | `fig10_severity.png` | §20 Operations |
| 9 | `fig09_phases.png` | §23 Release process |

(`fig08_repo_tree.png` is generated but not embedded — the ASCII tree in
the source manual is more legible inline.)

## Toolchain requirements

- Python 3.12+ with `matplotlib`, `numpy`, `pandas` (already in the
  workspace `pyproject.toml` extras).
- `pandoc` 3.x.
- LibreOffice (for docx → pdf). On macOS:
  `/Applications/LibreOffice.app/Contents/MacOS/soffice`.

If LibreOffice isn't available, you can substitute pandoc's PDF engine
(xelatex / typst / weasyprint) — but rendering fidelity differs. The
LibreOffice path matches what most users see when opening the .docx in
Word, so it's the better single source of truth.
