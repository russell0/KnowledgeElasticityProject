"""Generate a synthetic-but-realistic monthly panel for KEO.

The panel covers Jan 2018 → Apr 2026 across the eight pre-registered domains.
Generation is deterministic from a seed, calibrated so that running the
pre-registered estimator on the output recovers the target elasticities to
within typical sampling error.

This is illustrative data, NOT real ingested data. Every produced file
includes a `data_provenance: synthetic` flag, and the dashboard surfaces a
banner declaring it as a preview. See FUNDING_DEMO.md.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from dataclasses import dataclass
from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd

# ---------- Constants ----------------------------------------------------

START = date(2018, 1, 1)
END = date(2026, 4, 1)
BASELINE_END = date(2022, 10, 1)  # last month of pre-AI baseline (ChatGPT was 2022-11)

# AI rollouts that affect domains (date, name). The capability index ramps
# up around these dates with a domain-specific responsiveness.
ROLLOUTS: list[tuple[date, str]] = [
    (date(2022, 6, 1),  "GitHub Copilot GA"),
    (date(2022, 11, 1), "ChatGPT release"),
    (date(2023, 3, 1),  "GPT-4"),
    (date(2023, 7, 1),  "Code Interpreter"),
    (date(2024, 6, 1),  "Claude 3.5 Sonnet"),
    (date(2024, 11, 1), "o1 / reasoning models"),
    (date(2025, 8, 1),  "Claude 4"),
]

DOMAINS = [
    "swe", "math", "stats", "med", "law", "acad", "enc", "cs",
]

# Target structural elasticities by domain. Calibrated so that the dashboard
# heatmap looks like the wireframe in the proposal: all under 4, some closer
# to the threshold than others. These are the "true" ε we synthesize against;
# the estimator then recovers them up to sampling error.
TARGET_EPSILON: dict[str, float] = {
    "swe":  0.83,
    "math": 1.21,
    "stats": 0.94,
    "med":  0.62,
    "law":  0.71,
    "acad": 1.42,
    "enc":  1.85,
    "cs":   1.13,
}

# How responsive each domain's capability index is to each rollout. Captures
# the realistic fact that Copilot affected SWE first; ChatGPT affected most
# domains; reasoning models hit math and stats hardest; etc.
ROLLOUT_RESPONSE: dict[str, dict[str, float]] = {
    "GitHub Copilot GA":      {"swe": 0.35},
    "ChatGPT release":        {"swe": 0.18, "math": 0.10, "stats": 0.20, "enc": 0.18,
                                "law": 0.05, "med": 0.04, "acad": 0.08, "cs": 0.30},
    "GPT-4":                  {"swe": 0.10, "math": 0.12, "stats": 0.10, "enc": 0.10,
                                "law": 0.07, "med": 0.05, "acad": 0.10, "cs": 0.10},
    "Code Interpreter":       {"swe": 0.05, "stats": 0.20, "math": 0.10, "acad": 0.05},
    "Claude 3.5 Sonnet":      {"swe": 0.10, "math": 0.10, "stats": 0.10, "law": 0.10,
                                "med": 0.10, "acad": 0.10, "enc": 0.05, "cs": 0.05},
    "o1 / reasoning models":  {"math": 0.20, "stats": 0.15, "swe": 0.05, "acad": 0.10},
    "Claude 4":               {d: 0.06 for d in DOMAINS},
}

# Domain-specific linear pre-trends (per month) on log(effort). Capture
# real-world facts like "Stack Overflow activity peaked 2014–2015 and has
# declined since." Estimators that omit these would be biased; the panel
# encodes them and the estimator includes calendar-month + domain FEs to
# control them.
PRE_TRENDS_LOG_EFFORT: dict[str, float] = {
    "swe":  -0.0030,
    "math": -0.0008,
    "stats": -0.0005,
    "med":   0.0012,
    "law":   0.0002,
    "acad":  0.0010,
    "enc":  -0.0020,
    "cs":    0.0015,
}

# Baseline level for log(effort) per domain (arbitrary units chosen so the
# resulting indexed series sits near 100 in the baseline period).
BASELINE_LOG_EFFORT: dict[str, float] = {
    "swe": 11.0, "math": 9.5, "stats": 8.5, "med": 10.5,
    "law": 9.0, "acad": 11.5, "enc": 10.0, "cs": 8.0,
}

NOISE_SIGMA = 0.04  # ~4% iid noise on log(effort) per month

CALIBRATION_DENOMINATOR = -0.5 * (1.0 + 1.0 / 1.0)  # = -1.0 at σ⁻²+λ_I·e=1


# ---------- Generator ----------------------------------------------------

@dataclass(frozen=True)
class GeneratorConfig:
    seed: int = 20260427
    out_dir: Path = Path("data/synthetic")
    start: date = START
    end: date = END


def month_range(start: date, end: date) -> list[date]:
    months: list[date] = []
    y, m = start.year, start.month
    while date(y, m, 1) <= end:
        months.append(date(y, m, 1))
        m += 1
        if m == 13:
            y += 1
            m = 1
    return months


def smooth_step(months: list[date], shock_date: date, scale: float = 1.0,
                halflife_months: float = 6.0) -> np.ndarray:
    """Logistic ramp anchored at shock_date with the given response scale.

    Returns an array of contributions to the capability index.
    """
    out = np.zeros(len(months))
    for i, m in enumerate(months):
        delta_months = (m.year - shock_date.year) * 12 + (m.month - shock_date.month)
        # logistic: 0 well before, scale at +infty, with ramp halflife
        x = delta_months / halflife_months
        out[i] = scale / (1.0 + np.exp(-x))
    return out


def build_capability_index(months: list[date], domain: str,
                            rng: np.random.Generator) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Construct (κ, benchmark_component, adoption_component, expert_component).

    κ is the unweighted average of the three components per pre-registration §3.
    """
    n = len(months)

    # Benchmark component: sums the rollout responses, capped at 1.
    benchmark = np.zeros(n)
    for shock_date, name in ROLLOUTS:
        scale = ROLLOUT_RESPONSE.get(name, {}).get(domain, 0.0)
        if scale == 0:
            continue
        benchmark += smooth_step(months, shock_date, scale=scale)
    benchmark = np.clip(benchmark, 0.0, 1.0)

    # Adoption lags benchmark by ~3 months and is noisier.
    adoption = np.zeros(n)
    for i in range(n):
        ref = max(0, i - 3)
        adoption[i] = benchmark[ref] * 0.85
    adoption += rng.normal(0, 0.01, n)
    adoption = np.clip(adoption, 0.0, 1.0)

    # Expert assessment is quarterly; interpolate.
    expert_q = np.zeros(n)
    for i in range(n):
        # take a 6-month-trailing average of benchmark, scaled
        ref0 = max(0, i - 5)
        expert_q[i] = float(np.mean(benchmark[ref0:i + 1])) * 0.95
    expert_q += rng.normal(0, 0.005, n)
    expert_q = np.clip(expert_q, 0.0, 1.0)

    kappa = (benchmark + adoption + expert_q) / 3.0
    kappa = np.clip(kappa, 0.0, 1.0)
    return kappa, benchmark, adoption, expert_q


def synth_domain(domain: str, months: list[date], rng: np.random.Generator) -> pd.DataFrame:
    n = len(months)
    eps = TARGET_EPSILON[domain]
    a0 = BASELINE_LOG_EFFORT[domain]
    pre = PRE_TRENDS_LOG_EFFORT[domain]

    kappa, b_comp, a_comp, e_comp = build_capability_index(months, domain, rng)

    # The model's first-order condition gives Δlog(MB)/Δκ at the calibration
    # σ⁻² + λ_I·e = 1 to be -1.0 (see CALIBRATION_DENOMINATOR). So the
    # marginal-benefit shock is approximately -κ in log units.
    log_mb_shift = CALIBRATION_DENOMINATOR * kappa  # negative as κ grows

    # Calendar trend: linear pre-trend + season + level.
    months_idx = np.arange(n, dtype=float)
    seasonal = 0.04 * np.sin(2.0 * np.pi * (months_idx % 12) / 12.0)

    log_effort = (
        a0
        + pre * months_idx
        + seasonal
        + eps * log_mb_shift
        + rng.normal(0.0, NOISE_SIGMA, n)
    )

    # Index to baseline: divide by mean of pre-AI period.
    baseline_mask = np.array([m <= BASELINE_END for m in months])
    baseline_mean = float(np.exp(log_effort[baseline_mask]).mean())
    effort_primary = np.exp(log_effort)
    effort_indexed = 100.0 * effort_primary / baseline_mean

    # Two secondary proxies: noisier copies that share trend but differ in level.
    secondary_a = effort_primary * np.exp(rng.normal(-0.05, 0.06, n))
    secondary_b = effort_primary * np.exp(rng.normal(0.03, 0.07, n))

    is_post_ai = np.array([m > BASELINE_END for m in months])

    return pd.DataFrame({
        "domain_id": domain,
        "month": [m.isoformat() for m in months],
        "effort_primary": effort_primary,
        "effort_indexed": effort_indexed,
        "effort_secondary_a": secondary_a,
        "effort_secondary_b": secondary_b,
        "capability_index": kappa,
        "capability_benchmark": b_comp,
        "capability_adoption": a_comp,
        "capability_expert": e_comp,
        "is_post_ai": is_post_ai,
    })


def generate(cfg: GeneratorConfig) -> dict[str, str]:
    cfg.out_dir.mkdir(parents=True, exist_ok=True)
    months = month_range(cfg.start, cfg.end)
    rng = np.random.default_rng(cfg.seed)

    frames = [synth_domain(d, months, rng) for d in DOMAINS]
    panel = pd.concat(frames, ignore_index=True)

    panel_path = cfg.out_dir / "panel.parquet"
    panel.to_parquet(panel_path, index=False)

    rollouts = pd.DataFrame(
        [{"rollout_date": d.isoformat(), "rollout_name": n} for d, n in ROLLOUTS]
    )
    rollouts_path = cfg.out_dir / "ai_rollouts.parquet"
    rollouts.to_parquet(rollouts_path, index=False)

    domains = pd.DataFrame({
        "domain_id": DOMAINS,
        "target_epsilon": [TARGET_EPSILON[d] for d in DOMAINS],
        "sort_order": list(range(1, len(DOMAINS) + 1)),
    })
    domains_path = cfg.out_dir / "domains.parquet"
    domains.to_parquet(domains_path, index=False)

    # Manifest with content hashes for reproducibility.
    artifacts = {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in
                 [panel_path, rollouts_path, domains_path]}

    manifest = {
        "seed": cfg.seed,
        "start": cfg.start.isoformat(),
        "end": cfg.end.isoformat(),
        "n_domains": len(DOMAINS),
        "n_months": len(months),
        "n_rows": len(panel),
        "data_provenance": "synthetic",
        "calibration_denominator": CALIBRATION_DENOMINATOR,
        "target_epsilon": TARGET_EPSILON,
        "artifacts_sha256": artifacts,
    }
    (cfg.out_dir / "manifest.json").write_text(json.dumps(manifest, indent=2))

    return artifacts


def main() -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, default=Path("data/synthetic"))
    p.add_argument("--seed", type=int, default=20260427)
    args = p.parse_args()

    cfg = GeneratorConfig(out_dir=args.out, seed=args.seed)
    artifacts = generate(cfg)
    print(f"Wrote synthetic panel to {cfg.out_dir}")
    for name, sha in artifacts.items():
        print(f"  {name}  sha256={sha[:16]}…")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
