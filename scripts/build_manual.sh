#!/usr/bin/env bash
# Build the technical-manual deliverables: figures → docx → pdf.
#
# Inputs:  docs/TECHNICAL_MANUAL.md, docs/manual/figures/*.png
# Outputs: docs/manual/Technical_Manual.md         (source w/ figures)
#          docs/manual/Technical_Manual.docx       (Word)
#          docs/manual/Technical_Manual.pdf        (PDF)

set -euo pipefail
cd "$(dirname "$0")/.."

OUT="docs/manual"
mkdir -p "$OUT"

echo "[1/4] Generating figures..."
python3 scripts/build_manual_figures.py

echo "[2/4] Composing markdown with figures..."
python3 scripts/compose_manual_markdown.py

echo "[3/4] Converting markdown → docx (pandoc)..."
pandoc \
    "$OUT/Technical_Manual.md" \
    -o "$OUT/Technical_Manual.docx" \
    --from=markdown+raw_html+yaml_metadata_block+pipe_tables+grid_tables+fenced_divs \
    --toc --toc-depth=2 \
    --number-sections \
    --highlight-style=tango \
    --resource-path="$OUT" \
    --metadata=title:"Knowledge Elasticity Observatory" \
    --metadata=subtitle:"Technical Manual — v0.1.0" \
    --metadata=author:"Russell Hanson" \
    --metadata=date:"April 30, 2026"

echo "[4/4] Rendering docx → pdf (LibreOffice)..."
SOFFICE="/Applications/LibreOffice.app/Contents/MacOS/soffice"
if [[ ! -x "$SOFFICE" ]]; then
    SOFFICE=$(which soffice || which libreoffice)
fi
if [[ -z "${SOFFICE:-}" ]]; then
    echo "ERROR: no soffice / libreoffice on PATH" >&2
    exit 1
fi
"$SOFFICE" --headless --convert-to pdf --outdir "$OUT" "$OUT/Technical_Manual.docx" >/dev/null

ls -lh "$OUT/Technical_Manual."{md,docx,pdf}
echo
echo "Done."
