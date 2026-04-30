"""Compose docs/manual/Technical_Manual.md from the source manual + figures.

Reads docs/TECHNICAL_MANUAL.md and inserts figure references at marker
sections. Pandoc consumes the output.
"""
from __future__ import annotations

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs" / "TECHNICAL_MANUAL.md"
OUT = ROOT / "docs" / "manual" / "Technical_Manual.md"
OUT.parent.mkdir(parents=True, exist_ok=True)

# Each entry: (regex matched on heading line, markdown to insert *after* the
# section's first paragraph or block).
FIGURE_INSERTIONS: list[tuple[str, str]] = [
    # Note: §3 is handled separately by replace_ascii_diagrams below.
    (
        r"^## 5\. The eight domains",
        "\n![**Figure 2.** The eight pre-registered domains with their "
        "Okabe-Ito categorical color, hex code, and synthetic-target ε. "
        "The palette is colorblind-safe by construction; do not "
        "substitute.](figures/fig02_palette.png){width=92%}\n",
    ),
    (
        r"^## 7\. The math",
        "\n![**Figure 3.** Left: the AKO first-order condition "
        "MB(e) = MC(e) shifts left as AI precision τ_A rises, lowering "
        "equilibrium effort. Right: AKO Lemma 2 — the multiple-equilibria "
        "knowledge-collapse regime requires ε > 4. Vertical lines mark each "
        "domain's synthetic-target ε; all eight sit well below the "
        "threshold.](figures/fig03_ako_model.png){width=98%}\n",
    ),
    (
        r"^## 15\. Synthetic data",
        "\n![**Figure 4.** Synthetic AI capability index κ for the software-"
        "engineering domain, decomposed into its three components. "
        "Vertical dashed accents mark each AI rollout used as a DiD event."
        "](figures/fig04_capability_swe.png){width=98%}\n"
        "\n![**Figure 5.** Synthetic effort time series for software "
        "engineering, indexed to the pre-AI baseline mean. Shaded band: "
        "Jan 2018 – Oct 2022 (baseline period). Vertical accents: AI rollout "
        "dates.](figures/fig05_effort_swe.png){width=98%}\n"
        "\n![**Figure 6.** Recovered ε̂ versus synthetic-target ε across all "
        "eight domains. Color bars are 95% bootstrap CIs; black tick marks "
        "are the targets. The dashed accent line is the AKO collapse "
        "threshold ε = 4.](figures/fig06_recovery.png){width=98%}\n",
    ),
    (
        r"^## 16\. Reproducibility contract",
        "\n![**Figure 7.** The reproducibility triple. The triple "
        "`(input_data_hash, code_commit_sha, config_hash)` uniquely "
        "determines the result. `make reproduce ESTIMATE_ID=<id>` "
        "asserts agreement to 1e-4 on β̂ and ε̂."
        "](figures/fig07_reproducibility.png){width=88%}\n",
    ),
    (
        r"^## 20\. Operations",
        "\n![**Figure 8.** Severity ladder. Response time and communication "
        "scale with public visibility of the issue. Sev-1 is reserved for "
        "user-visible failures and reproducibility breakage."
        "](figures/fig10_severity.png){width=98%}\n",
    ),
    (
        r"^## 23\. Release process",
        "\n![**Figure 9.** 24-month phased delivery plan from the proposal. "
        "v0.1 sits at month 0; phase 1 (Foundation) is the next milestone."
        "](figures/fig09_phases.png){width=98%}\n",
    ),
]


FIG1_REPLACEMENT = (
    "![**Figure 1.** KEO system architecture. Data flows in one direction; "
    "ingestion never reads from marts and the dashboard never writes to "
    "PostgreSQL.](figures/fig01_architecture.png){width=92%}\n"
)


def replace_ascii_diagrams(src: str) -> str:
    """Replace the ASCII pipeline diagram in §3 with the actual figure.

    The diagram is the first fenced code block after the `## 3. System
    architecture` heading. We swap that block for the figure markdown.
    """
    lines = src.split("\n")
    out: list[str] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        out.append(line)
        if line.startswith("## 3. System architecture"):
            # Skip blank lines and find the next fenced code block.
            j = i + 1
            while j < len(lines) and lines[j].strip() == "":
                out.append(lines[j])
                j += 1
            if j < len(lines) and lines[j].startswith("```"):
                # Skip until closing fence.
                k = j + 1
                while k < len(lines) and not lines[k].startswith("```"):
                    k += 1
                # Replace [j, k] with the figure.
                out.append(FIG1_REPLACEMENT)
                i = k + 1
                continue
        i += 1
    return "\n".join(out)


def insert_figures(src: str) -> str:
    """Walk through the source line-by-line and inject figure refs.

    For each insertion rule we look for the heading, then for the next
    paragraph end, then drop the figure markdown right after.
    """
    lines = src.split("\n")
    out: list[str] = []
    i = 0
    pending_inserts: list[tuple[int, str]] = []  # (line_index, content)

    # Find section header line indices and pair with insertions.
    insertion_after_heading_idx: dict[int, str] = {}
    for pattern, fig_md in FIGURE_INSERTIONS:
        rx = re.compile(pattern)
        for j, line in enumerate(lines):
            if rx.match(line):
                insertion_after_heading_idx[j] = fig_md
                break

    # Walk lines; after a flagged heading, look for end of next paragraph.
    flagged_heading: int | None = None
    for j, line in enumerate(lines):
        out.append(line)
        if j in insertion_after_heading_idx:
            flagged_heading = j
            inject = insertion_after_heading_idx[j]
        elif flagged_heading is not None and j > flagged_heading + 1:
            # Inject the figure right after the first non-heading paragraph
            # ends (a blank line that is not the line right after the heading).
            if line.strip() == "" and lines[j - 1].strip() != "":
                # Avoid injecting twice
                if "<!--FIGURE-INSERTED-->" not in "".join(out[-3:]):
                    out.append(insertion_after_heading_idx[flagged_heading].lstrip("\n"))
                    out.append("<!--FIGURE-INSERTED-->")
                    flagged_heading = None
    return "\n".join(out)


def add_yaml_header(body: str) -> str:
    return (
        "---\n"
        'title: "Knowledge Elasticity Observatory"\n'
        'subtitle: "Technical Manual — v0.1.0"\n'
        'author: "Russell Hanson"\n'
        'date: "April 30, 2026"\n'
        "lang: en\n"
        "geometry: margin=1in\n"
        "documentclass: article\n"
        "fontsize: 11pt\n"
        "linestretch: 1.15\n"
        "colorlinks: true\n"
        "linkcolor: NavyBlue\n"
        "urlcolor: BrickRed\n"
        "...\n\n"
        + body
    )


def main() -> int:
    src = SRC.read_text()
    src = replace_ascii_diagrams(src)
    augmented = insert_figures(src)
    final = add_yaml_header(augmented)
    OUT.write_text(final)
    print(f"Wrote {OUT} ({len(final)} chars)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
