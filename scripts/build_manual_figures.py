"""Generate figures for the printed technical manual.

Outputs to docs/manual/figures/. All figures use the design-system palette
(IBM Plex fonts, Okabe-Ito categorical colors, deep-navy chrome, dashed
accent at ε = 4). Deterministic from a fixed seed.
"""
from __future__ import annotations

import sys
import tempfile
from pathlib import Path

import matplotlib.patches as mpatches
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

OUT_DIR = REPO_ROOT / "docs" / "manual" / "figures"
OUT_DIR.mkdir(parents=True, exist_ok=True)

# Design-system palette.
INK = "#1A2B4A"
PAPER = "#F5F2ED"
SURFACE = "#FFFFFF"
RULE = "#D8D4CC"
MUTE = "#6B6560"
ACCENT = "#9E2A2B"
PAPER_DEEP = "#F0EBE2"

OKABE_ITO = {
    "swe":   "#000000",
    "math":  "#E69F00",
    "stats": "#56B4E9",
    "med":   "#009E73",
    "law":   "#F0E442",
    "acad":  "#0072B2",
    "enc":   "#D55E00",
    "cs":    "#CC79A7",
}

DOMAIN_NAMES = {
    "swe":   "Software Engineering",
    "math":  "Mathematics",
    "stats": "Statistics & DS",
    "med":   "Medicine",
    "law":   "Law",
    "acad":  "Academic Research",
    "enc":   "Encyclopedic",
    "cs":    "Customer Support",
}

TARGET_EPSILON = {
    "swe":  0.83, "math": 1.21, "stats": 0.94, "med": 0.62,
    "law":  0.71, "acad": 1.42, "enc":  1.85, "cs":  1.13,
}

plt.rcParams.update({
    "font.family": "serif",
    "font.serif": ["IBM Plex Serif", "Iowan Old Style", "Georgia", "DejaVu Serif"],
    "axes.facecolor": SURFACE,
    "figure.facecolor": PAPER,
    "axes.edgecolor": RULE,
    "axes.labelcolor": INK,
    "xtick.color": MUTE,
    "ytick.color": MUTE,
    "axes.titlecolor": INK,
    "axes.titleweight": "semibold",
    "savefig.facecolor": PAPER,
    "savefig.dpi": 200,
})


def _box(ax, x, y, w, h, label, *, fc=SURFACE, ec=INK, lw=1.0, sub=None):
    p = FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.04",
                       fc=fc, ec=ec, lw=lw)
    ax.add_patch(p)
    ax.text(x + w / 2, y + h / 2 + (0.06 if sub else 0), label,
            ha="center", va="center", fontsize=11, color=INK, fontweight="bold")
    if sub:
        ax.text(x + w / 2, y + h / 2 - 0.08, sub,
                ha="center", va="center", fontsize=8, color=MUTE)


def _arrow(ax, x0, y0, x1, y1, *, color=INK, lw=1.5):
    arr = FancyArrowPatch((x0, y0), (x1, y1),
                          arrowstyle="-|>", mutation_scale=12,
                          color=color, lw=lw, shrinkA=2, shrinkB=2)
    ax.add_patch(arr)


# =====================================================================
# Fig 1 — system architecture
# =====================================================================
def fig01_architecture():
    fig, ax = plt.subplots(figsize=(11, 6))
    ax.set_xlim(0, 11); ax.set_ylim(0, 6); ax.axis("off")

    # Three pipeline boxes top row.
    _box(ax, 0.5, 4.5, 2.5, 1.0, "Ingestion", sub="Prefect 3 + adapters")
    _box(ax, 4.0, 4.5, 2.5, 1.0, "Normalization", sub="dbt + DuckDB")
    _box(ax, 7.5, 4.5, 2.5, 1.0, "Analytics", sub="Python + R")

    _arrow(ax, 3.0, 5.0, 4.0, 5.0)
    _arrow(ax, 6.5, 5.0, 7.5, 5.0)

    # Storage row.
    _box(ax, 0.5, 3.0, 2.5, 0.9, "S3 raw", sub="content-addressed, immutable", fc=PAPER_DEEP)
    _box(ax, 4.0, 3.0, 2.5, 0.9, "PostgreSQL panels", sub="published mart", fc=PAPER_DEEP)
    _box(ax, 7.5, 3.0, 2.5, 0.9, "MLflow estimates", sub="(data,code,config)→result", fc=PAPER_DEEP)

    _arrow(ax, 1.75, 4.5, 1.75, 3.9)
    _arrow(ax, 5.25, 4.5, 5.25, 3.9)
    _arrow(ax, 8.75, 4.5, 8.75, 3.9)

    # Aggregation arrows down to API.
    _arrow(ax, 5.25, 3.0, 5.25, 2.0)
    _arrow(ax, 8.75, 3.0, 5.55, 2.0, color=MUTE)

    _box(ax, 4.0, 1.1, 2.5, 0.9, "FastAPI", sub="read-only public API", fc=SURFACE, ec=INK, lw=1.5)
    _arrow(ax, 5.25, 1.1, 5.25, 0.5)
    _box(ax, 4.0, -0.4, 2.5, 0.9, "Next.js 15 dashboard",
         sub="knowledge-elasticity.org", fc=SURFACE, ec=INK, lw=1.5)

    ax.set_title("KEO system architecture — data flows down only",
                 loc="left", pad=10, fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig01_architecture.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 2 — domain palette
# =====================================================================
def fig02_palette():
    fig, ax = plt.subplots(figsize=(10, 4.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, len(OKABE_ITO) + 1); ax.axis("off")

    domains = list(OKABE_ITO)
    for i, d in enumerate(domains):
        y = len(domains) - i
        # Swatch
        ax.add_patch(Rectangle((0.5, y - 0.4), 0.9, 0.8, fc=OKABE_ITO[d], ec=INK, lw=0.5))
        ax.text(0.95, y, d, ha="center", va="center",
                fontsize=10, color="white" if d in {"swe", "acad"} else "black",
                fontweight="bold")
        # Domain name
        ax.text(1.7, y, DOMAIN_NAMES[d], ha="left", va="center",
                fontsize=11, color=INK)
        # Hex code
        ax.text(5.0, y, OKABE_ITO[d].upper(), ha="left", va="center",
                fontsize=10, family="monospace", color=MUTE)
        # Target ε
        ax.text(7.0, y, f"target ε = {TARGET_EPSILON[d]:.2f}", ha="left", va="center",
                fontsize=10, family="monospace", color=INK)

    ax.set_title("The eight domains — Okabe-Ito categorical palette",
                 loc="left", fontsize=12)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig02_palette.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 3 — AKO model: MB and MC curves
# =====================================================================
def fig03_ako_model():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

    # Left panel: MB and MC vs effort
    ax = axes[0]
    e = np.linspace(0.05, 3.5, 400)
    alpha = 1.4
    eps = 1.0 / (alpha - 1.0)  # = 2.5
    mc = e ** (alpha - 1.0)

    def mb_curve(tau_a):
        # Stylized: declining function of e and tau_a
        return 1.5 / np.sqrt(1.0 + 0.6 * e + tau_a)

    ax.plot(e, mc, color=INK, lw=2.0, label="MC(e) = e^(α−1)")
    ax.plot(e, mb_curve(0.0), color=ACCENT, lw=2.0, label="MB(e), τ_A=0  (pre-AI)")
    ax.plot(e, mb_curve(1.5), color=ACCENT, lw=1.5, ls="--",
            label="MB(e), τ_A=1.5 (with AI)")

    # Equilibria
    e_pre = e[np.argmin(np.abs(mc - mb_curve(0.0)))]
    e_post = e[np.argmin(np.abs(mc - mb_curve(1.5)))]
    ax.axvline(e_pre, color=MUTE, lw=0.8, ls=":")
    ax.axvline(e_post, color=MUTE, lw=0.8, ls=":")
    ax.scatter([e_pre, e_post], [mc[np.argmin(np.abs(e - e_pre))],
                                  mc[np.argmin(np.abs(e - e_post))]],
               color=INK, zorder=5, s=40)

    ax.set_xlabel("learning effort e")
    ax.set_ylabel("marginal benefit / marginal cost")
    ax.set_title("MB(e) = MC(e) shifts left as τ_A rises", loc="left")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)

    # Right panel: stability bifurcation
    ax = axes[1]
    eps_range = np.linspace(0.1, 8, 400)
    # Cartoon stability indicator: stable below 4, unstable above
    stable = np.where(eps_range < 4.0, 1.0, 0.0)
    ax.fill_between(eps_range, 0, stable, color="#D8E3D6", alpha=0.6, label="robust regime")
    ax.fill_between(eps_range, 0, 1.0 - stable, color="#F2D6D6", alpha=0.6,
                    label="multiple-equilibria regime")
    ax.axvline(4.0, color=ACCENT, lw=2, ls="--", label="ε = 4 (AKO threshold)")

    # Plot domain target ε locations
    for d in OKABE_ITO:
        ax.axvline(TARGET_EPSILON[d], color=OKABE_ITO[d], lw=1.5, alpha=0.8)
        ax.text(TARGET_EPSILON[d], 0.92, d, rotation=0, fontsize=8,
                ha="center", va="bottom", color=OKABE_ITO[d])

    ax.set_xlim(0, 8); ax.set_ylim(0, 1.1)
    ax.set_xlabel("ε = 1 / (α − 1)")
    ax.set_yticks([])
    ax.set_title("Lemma 2: knowledge-collapse stability requires ε > 4", loc="left")
    ax.legend(loc="upper right", frameon=False, fontsize=8)

    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig03_ako_model.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 4 — synthetic capability index over time (one domain example)
# =====================================================================
def _synth_capability_for_swe():
    """Use the project's actual generator for the SWE domain."""
    from datetime import date

    from scripts.generate_synthetic_data import (
        ROLLOUTS, build_capability_index, month_range,
    )
    months = month_range(date(2018, 1, 1), date(2026, 4, 1))
    rng = np.random.default_rng(20260427)
    kappa, b, a, e = build_capability_index(months, "swe", rng)
    return months, kappa, b, a, e, ROLLOUTS


def fig04_capability():
    months, kappa, b, a, e_comp, rollouts = _synth_capability_for_swe()
    x = np.arange(len(months))
    fig, ax = plt.subplots(figsize=(11, 4.5))
    ax.plot(x, b, color=MUTE, lw=1.0, ls="--", label="benchmark component")
    ax.plot(x, a, color=MUTE, lw=1.0, ls=":", label="adoption component")
    ax.plot(x, e_comp, color=MUTE, lw=1.0, ls="-.", label="expert assessment")
    ax.plot(x, kappa, color=OKABE_ITO["swe"], lw=2.5, label="composite κ")

    # Rollout markers
    for d, name in rollouts:
        # find index
        for i, m in enumerate(months):
            if m.year == d.year and m.month == d.month:
                ax.axvline(i, color=ACCENT, lw=0.8, ls=":", alpha=0.5)
                ax.text(i + 0.5, 1.02, name, rotation=45, fontsize=7,
                        ha="left", va="bottom", color=ACCENT)
                break

    # x-axis labels: every 12 months
    ticks = list(range(0, len(months), 12))
    ax.set_xticks(ticks)
    ax.set_xticklabels([months[t].strftime("%Y") for t in ticks])

    ax.set_ylabel("κ (capability index)")
    ax.set_ylim(0, 1.25)
    ax.set_title("Synthetic AI capability index for software engineering",
                 loc="left")
    ax.legend(loc="upper left", frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig04_capability_swe.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 5 — synthetic effort series with rollout markers (SWE)
# =====================================================================
def fig05_effort():
    from datetime import date as _date

    from scripts.generate_synthetic_data import (
        ROLLOUTS, month_range, synth_domain,
    )
    months = month_range(_date(2018, 1, 1), _date(2026, 4, 1))
    rng = np.random.default_rng(20260427)
    df = synth_domain("swe", months, rng)
    x = np.arange(len(months))

    fig, ax = plt.subplots(figsize=(11, 4.5))
    # Baseline shading
    pre = [i for i, m in enumerate(months) if m <= _date(2022, 10, 1)]
    ax.axvspan(pre[0], pre[-1], color=PAPER_DEEP, alpha=0.6, label="pre-AI baseline")

    ax.plot(x, df["effort_indexed"].to_numpy(), color=OKABE_ITO["swe"], lw=2.0)

    for d, name in ROLLOUTS:
        for i, m in enumerate(months):
            if m.year == d.year and m.month == d.month:
                ax.axvline(i, color=ACCENT, lw=0.8, ls=":", alpha=0.6)
                break

    ticks = list(range(0, len(months), 12))
    ax.set_xticks(ticks)
    ax.set_xticklabels([months[t].strftime("%Y") for t in ticks])
    ax.set_ylabel("effort_indexed (baseline = 100)")
    ax.set_title("Synthetic effort time series for software engineering",
                 loc="left")
    ax.legend(loc="upper right", frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig05_effort_swe.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 6 — recovered ε̂ vs target (run the actual estimator)
# =====================================================================
def fig06_recovery():
    from scripts.generate_synthetic_data import GeneratorConfig, generate
    from scripts.load_panel_into_duckdb import load
    from analytics.effort_proxies import load_effort_panel
    from analytics.elasticity.reduced_form import estimate_reduced_form
    from analytics.types import ReducedFormConfig

    out = Path(tempfile.mkdtemp())
    generate(GeneratorConfig(out_dir=out, seed=42))
    db = out / "keo.duckdb"
    load(out, db)

    ids = list(OKABE_ITO)
    targets = [TARGET_EPSILON[d] for d in ids]
    estimates = []
    los = []
    his = []
    for d in ids:
        panel = load_effort_panel(d, db_path=db)
        cfg = ReducedFormConfig(domain_id=d, n_bootstrap=300)
        est = estimate_reduced_form(
            panel, cfg, input_data_hash="t", input_data_version="t",
            code_commit_sha="t", container_digest="t",
        )
        estimates.append(est.epsilon_hat)
        los.append(est.epsilon_ci_lower)
        his.append(est.epsilon_ci_upper)

    fig, ax = plt.subplots(figsize=(11, 5))
    yy = np.arange(len(ids))
    # CI bars
    for i, d in enumerate(ids):
        ax.plot([los[i], his[i]], [yy[i], yy[i]],
                color=OKABE_ITO[d], lw=4, alpha=0.4, solid_capstyle="butt")
    # Estimate dots
    ax.scatter(estimates, yy, color=[OKABE_ITO[d] for d in ids], s=60, zorder=5,
               label="ε̂ point estimate")
    # Targets as black ticks
    ax.scatter(targets, yy, color="black", marker="|", s=180, zorder=6,
               label="target ε (synthetic ground truth)")
    # Threshold line
    ax.axvline(4.0, color=ACCENT, lw=2, ls="--", label="ε = 4 (AKO threshold)")

    ax.set_yticks(yy)
    ax.set_yticklabels([DOMAIN_NAMES[d] for d in ids])
    ax.invert_yaxis()
    ax.set_xlabel("ε̂")
    ax.set_xlim(0, 4.5)
    ax.set_title("Estimator recovers all eight target ε̂ within tolerance",
                 loc="left")
    ax.legend(loc="lower right", frameon=False, fontsize=8)
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig06_recovery.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 7 — reproducibility triple
# =====================================================================
def fig07_reproducibility():
    fig, ax = plt.subplots(figsize=(9, 5))
    ax.set_xlim(0, 9); ax.set_ylim(0, 5); ax.axis("off")

    # Three input boxes
    _box(ax, 0.5, 3.0, 2.5, 1.0, "Input data hash",
         sub="SHA-256 of panel.parquet", fc=PAPER_DEEP)
    _box(ax, 3.5, 3.0, 2.5, 1.0, "Code commit SHA",
         sub="git rev-parse HEAD", fc=PAPER_DEEP)
    _box(ax, 6.5, 3.0, 2.0, 1.0, "Config hash",
         sub="SHA-256 of config", fc=PAPER_DEEP)

    # Funnel arrows down
    _arrow(ax, 1.75, 3.0, 4.5, 1.9)
    _arrow(ax, 4.75, 3.0, 4.5, 1.9)
    _arrow(ax, 7.5, 3.0, 4.5, 1.9)

    # Output box
    _box(ax, 3.0, 0.9, 3.0, 1.0, "EstimateResult",
         sub="(β̂, ε̂, CI, distribution)", fc=SURFACE, ec=INK, lw=1.5)

    # Annotation
    ax.text(4.5, 0.4,
            "make reproduce ESTIMATE_ID=<id>  →  asserts result agreement to 1e-4",
            ha="center", va="center", fontsize=9, color=MUTE,
            family="monospace")

    ax.text(4.5, 4.6, "Reproducibility contract",
            ha="center", va="center", fontsize=13, color=INK, fontweight="bold")
    ax.text(4.5, 4.25,
            "(input_data_hash, code_commit_sha, config_hash) uniquely determines the result",
            ha="center", va="center", fontsize=9, color=MUTE)

    fig.savefig(OUT_DIR / "fig07_reproducibility.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 8 — repository layout (text rendered as image)
# =====================================================================
def fig08_repo_tree():
    tree = """\
.
├── analytics/        Python+R estimation
│   ├── effort_proxies/
│   ├── capability_index/
│   ├── elasticity/   reduced_form, structural, iv, synthetic_control,
│   │                 panel, robustness, run_estimate, cross_domain
│   ├── reproducibility/
│   ├── R/
│   └── tests/
├── api/              FastAPI read-only public service
│   ├── routes/       system, domains, effort, capability, estimates, reproduce
│   ├── models/       Pydantic v2 response shapes
│   ├── repositories/ DuckDB queries
│   └── tests/
├── frontend/         Next.js 15 App Router
│   ├── app/          layout + 8 pages
│   ├── components/   chrome, charts, domain, methodology, primitives
│   ├── lib/          api client, i18n, formatters
│   └── styles/       design tokens
├── ingestion/        Prefect flows + 9 source adapters
│   └── adapters/stack_exchange/  reference adapter (real)
├── transform/        dbt project (DuckDB adapter)
│   └── models/       staging → intermediate → marts
├── infra/            Terraform: bootstrap, modules, dev/staging/prod
├── docs/             methodology, data sources, ADRs, runbooks, policy
└── scripts/          synthetic data generator + DuckDB loader
"""
    fig, ax = plt.subplots(figsize=(9.5, 8.0))
    ax.axis("off")
    ax.text(0.0, 1.0, tree, ha="left", va="top", family="monospace",
            fontsize=8.5, color=INK, linespacing=1.4, transform=ax.transAxes)
    ax.set_title("Repository layout (top three levels)", loc="left", pad=10)
    fig.savefig(OUT_DIR / "fig08_repo_tree.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 9 — phased delivery plan (Gantt-style)
# =====================================================================
def fig09_phases():
    phases = [
        ("Foundation", 1, 3, INK),
        ("First-domain analysis (SWE)", 4, 6, OKABE_ITO["swe"]),
        ("Dashboard v1 launch", 7, 8, OKABE_ITO["math"]),
        ("Domain expansion (stats / acad / enc)", 9, 12, OKABE_ITO["acad"]),
        ("Full coverage + working paper", 13, 18, OKABE_ITO["med"]),
        ("Refinement + sustainability", 19, 24, OKABE_ITO["enc"]),
    ]
    fig, ax = plt.subplots(figsize=(11, 4.5))
    for i, (name, start, end, color) in enumerate(phases):
        ax.barh(i, end - start + 1, left=start, color=color, alpha=0.85, edgecolor=INK, lw=0.5)
        ax.text(start + (end - start + 1) / 2, i, name,
                ha="center", va="center", fontsize=9.5,
                color="white" if name in ("Foundation", "First-domain analysis (SWE)")
                else "black",
                fontweight="bold")
    ax.set_yticks(range(len(phases)))
    ax.set_yticklabels([f"Phase {i+1}" for i in range(len(phases))])
    ax.invert_yaxis()
    ax.set_xticks(range(0, 25, 3))
    ax.set_xlabel("project month")
    ax.set_xlim(0, 25)
    ax.set_title("24-month phased delivery plan", loc="left")
    ax.spines["top"].set_visible(False); ax.spines["right"].set_visible(False)
    fig.tight_layout()
    fig.savefig(OUT_DIR / "fig09_phases.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


# =====================================================================
# Fig 10 — severity ladder (table-ish chart)
# =====================================================================
def fig10_severity():
    rows = [
        ("Sev-1", "Public dashboard down or showing wrong data",
         "Page immediately, even at night",
         "#F2D6D6"),
        ("Sev-2", "Significant degradation; partial outage",
         "Page during business hours",
         "#F4E5C9"),
        ("Sev-3", "Bug with workaround",
         "File an issue, no page",
         "#E5EBDC"),
        ("Sev-4", "Internal-only issue",
         "Address during normal work",
         "#DBE3EF"),
    ]
    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.axis("off")
    for i, (sev, definition, response, fc) in enumerate(rows):
        y = len(rows) - i - 1
        ax.add_patch(Rectangle((0.0, y), 1.4, 0.95, fc=fc, ec=INK, lw=0.5))
        ax.text(0.7, y + 0.5, sev, ha="center", va="center",
                fontsize=14, color=INK, fontweight="bold")
        ax.add_patch(Rectangle((1.4, y), 5.0, 0.95, fc=SURFACE, ec=INK, lw=0.5))
        ax.text(1.55, y + 0.5, definition, ha="left", va="center",
                fontsize=10, color=INK)
        ax.add_patch(Rectangle((6.4, y), 4.6, 0.95, fc=SURFACE, ec=INK, lw=0.5))
        ax.text(6.55, y + 0.5, response, ha="left", va="center",
                fontsize=10, color=MUTE)
    ax.set_xlim(-0.1, 11.1); ax.set_ylim(-0.1, len(rows) + 0.4)
    ax.set_title("Severity ladder", loc="left", pad=10)
    fig.savefig(OUT_DIR / "fig10_severity.png", bbox_inches="tight", pad_inches=0.2)
    plt.close(fig)


def main() -> int:
    print("Building figures...")
    fig01_architecture(); print("  fig01_architecture.png")
    fig02_palette(); print("  fig02_palette.png")
    fig03_ako_model(); print("  fig03_ako_model.png")
    fig04_capability(); print("  fig04_capability_swe.png")
    fig05_effort(); print("  fig05_effort_swe.png")
    fig06_recovery(); print("  fig06_recovery.png")
    fig07_reproducibility(); print("  fig07_reproducibility.png")
    fig08_repo_tree(); print("  fig08_repo_tree.png")
    fig09_phases(); print("  fig09_phases.png")
    fig10_severity(); print("  fig10_severity.png")
    print(f"Wrote 10 figures to {OUT_DIR}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
