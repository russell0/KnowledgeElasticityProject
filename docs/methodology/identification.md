# Identification strategy

This document mirrors `PRE_REGISTRATION.md` for technical readers — it walks
the math from the AKO first-order condition to the estimating equations
that `analytics/elasticity/` actually fits.

## 1. The model

Acemoglu, Kong, and Ozdaglar (NBER WP 34910, 2026) — hereafter AKO — model
short-lived agents that choose costly learning effort `e` at convex cost
`(1/α) · e^α` with α > 1. Effort produces two signals: a private signal
`s^I` about the agent-specific state with precision `λ_I·e`, and a public
signal `s^C` about the common state with precision `λ_G·e` aggregated
within an island of size I. The common state evolves as a random walk

```
θ_{t+1} = θ_t + ε_t,    ε_t ∼ N(0, Σ²).
```

Agentic AI is modeled as an additional context-specific signal `s^A` with
precision `τ_A`. AKO impose Assumption 1: ΔI = 0 (context-specific
knowledge has zero standalone value) and ΔX > 0 (general and
context-specific knowledge are complementary).

Setting marginal benefit equal to marginal cost yields the equilibrium
effort condition

```
MB(e) = ΔX · G(X) · λ_I · g(σ⁻² + λ_I·e + τ_A)         (1)

where g(τ) = ϕ(√τ)/√τ   and   G(τ) = 2Φ(√τ) − 1.

MC(e) = e^(α−1).                                       (2)
```

Setting (1) = (2) and taking logs gives

```
log(e) = ε · log(MB) + const,    ε = 1 / (α − 1).      (3)
```

AKO Lemma 2: the knowledge-collapse steady state X = 0 is *locally
stable* iff α − 1 < ¼, equivalently **ε > 4**. This single inequality is
the empirical pivot of the project.

## 2. From FOC to estimating equation

Treating κ ∈ [0, 1] as a linear proxy for τ_A, differentiating (1) gives

```
∂log(MB)/∂κ = -½ · (1 + 1 / (σ⁻² + λ_I·e + τ_A))      (4)
```

at the calibration baseline σ⁻² + λ_I·e = 1, τ_A = 0. The denominator is
exactly −1.

The reduced-form regression for one domain is

```
log(effort_t) = α + δ·t + γ_m + β · κ_t + u_t          (5)
```

with `γ_m` calendar-month fixed effects and `δ·t` a linear time trend.
Standard errors are HC3-robust; CIs come from a 1,000-iteration residual
bootstrap with a fixed seed. The structural step inverts (4):

```
ε̂ = β̂ / (∂log(MB)/∂κ) = -β̂ at the default calibration.
```

## 3. Effort proxies

Per pre-registration §3, each domain has one *primary* and two
*secondary* effort proxies. Secondary proxies feed the alternative-proxy
robustness check. The synthetic data generator preserves this structure
so the robustness suite exercises the same code paths real data will.

## 4. AI capability index κ

`κ_{d,t}` is the unweighted mean of three components — frontier benchmark
performance, adoption indicator, expert-assessment median — clipped to
[0, 1]. Sensitivity analyses report estimates with each component used
individually (robustness check #3).

## 5. Identification

We exploit AI rollouts (Copilot 2022-06, ChatGPT 2022-11, GPT-4 2023-03,
Code Interpreter 2023-07, Claude 3.5 2024-06, o1 2024-11, Claude 4
2025-08) as exogenous shocks to the marginal return to effort. Critical
threats to identification are listed in §7.

## 6. Specifications (binding, per pre-registration §4)

| ID | Status | Module |
|----|--------|--------|
| `reduced_form_did_v1` | Primary | `analytics/elasticity/reduced_form.py` |
| `iv_2sls_v1` | Secondary | `analytics/elasticity/iv.py` |
| `synthetic_control_v1` | Secondary | `analytics/elasticity/synthetic_control.py` |
| `panel_within_v1` | Exploratory | `analytics/elasticity/panel.py` (stub) |

## 7. Threats to validity

- **Platform substitution.** Stack Overflow → Discord/Slack confounds raw counts. We triangulate with non-platform proxies and explicitly model platform-level confounders.
- **Pre-existing trends.** SO peaked 2014–2015 and has declined since. Calendar-month FEs + linear trend control for this; placebo tests on pre-AI subperiods test the residual.
- **AI as productivity enhancement.** Reduced effort per task vs. knowledge depletion. We triangulate effort proxies with output-quality measures (citation rates, defect rates, answer acceptance rates).
- **Selection in adoption.** Skilled workers adopt AI first. The IV specification instruments adoption with frontier capability.
- **Aggregation level.** ε is individual; data is aggregated. Within-developer panels (phase 4+) compare aggregate and individual estimates.

## 8. Calibration sensitivity

The structural step depends on a calibration of σ⁻² + λ_I·e. Default = 1.0
per pre-registration. Sensitivity bounds reported over the grid {0.1, 0.5,
1.0, 2.0, 5.0, 10.0}. The methodology page surfaces this interactively.

## 9. Cross-language verification

Every Python estimator has an R counterpart in `analytics/R/`. CI runs
both on the same fixture and asserts agreement to 1e-4 on β̂.

## 10. Pre-registration and amendments

The full pre-registration is in `PRE_REGISTRATION.md` at the repo root and
on the OSF (DOI pending). All amendments are dated, signed, and disclosed
in any paper or release affected.
