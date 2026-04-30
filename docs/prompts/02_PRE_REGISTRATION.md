# PRE_REGISTRATION.md — Identification Strategy

This document constitutes the binding pre-registration for the KEO project. Before any analysis is run on real data, this document is locked, signed, and posted publicly to the OSF (Open Science Framework) and AEA RCT Registry.

**Locked on:** [DATE TO BE FILLED AT PROJECT START]
**OSF DOI:** [TO BE FILLED]
**AEA Registry ID:** [TO BE FILLED]
**Signed by:** Russell Hanson (PI), [Econometrician], [Advisory Board Member]

Any deviation from this document must be documented in `docs/decisions/` as an amendment, with date, reason, and which component changed.

---

## 1. Research Question

Does the empirical condition ε > 4 — under which the Acemoglu–Kong–Ozdaglar (NBER WP 34910) model predicts a stable knowledge-collapse steady state — hold in any of eight pre-specified knowledge domains?

## 2. Hypotheses

**H1 (primary).** Across all eight domains, the estimated effort elasticity ε̂ falls below the AKO collapse threshold of 4.

**H2 (alternative).** In at least one domain, the estimated effort elasticity ε̂ exceeds 4 with the upper bound of the 95% confidence interval also exceeding 4.

**Decision rule.** We reject H1 in favor of H2 for any domain where the primary specification yields a point estimate ε̂ > 4 AND the lower bound of the 95% CI > 4.

## 3. Data

### Effort proxies (one primary per domain, others as robustness)

| Domain | Primary proxy | Source |
|--------|--------------|--------|
| swe | Monthly Stack Overflow Q&A volume | Stack Exchange Data Dump |
| math | Monthly Math.SE post volume | Stack Exchange Data Dump |
| stats | Monthly CrossValidated post volume | Stack Exchange Data Dump |
| med | Monthly PubMed publication count by MeSH category | NCBI bulk |
| law | Monthly federal court opinion count | CourtListener |
| acad | Monthly OpenAlex publication count by concept | OpenAlex S3 |
| enc | Monthly active editor count on English Wikipedia by topic | Wikimedia dumps |
| cs | Monthly post volume in pre-specified subreddits | Pushshift archive |

### AI capability index

A composite τ_A,d,t for each domain d at month t, computed as the unweighted average of three normalized components:

1. **Frontier benchmark performance:** the maximum score on domain-relevant benchmarks (HumanEval/SWE-bench for swe; MATH/AIME for math; MedQA/MultiMedQA for med; LegalBench for law; HELM-MMLU for general) achieved by any frontier model released by month t. Normalized to [0, 1].

2. **Adoption indicator:** the fraction of domain practitioners reporting AI tool use in the most recent Stanford AI Index, GitHub Octoverse, or Stack Overflow Developer Survey covering month t. Normalized to [0, 1].

3. **Expert assessment:** the median response from our quarterly survey of 8 domain experts to the question "What fraction of routine professional work in this domain could be performed by current AI systems with acceptable quality?" Normalized to [0, 1].

Months between expert assessment quarters use linear interpolation.

### Sample

Monthly observations from January 2018 through the latest complete month at the time of analysis. Pre-AI baseline period is defined as January 2018 through October 2022 (immediately before ChatGPT release). Post-AI period is November 2022 through latest.

## 4. Estimating Equations

### 4.1 Reduced-form difference-in-differences (PRIMARY)

```
log(effort_{d,t}) = α_d + γ_t + β · κ_{d,t} + X_{d,t}'·θ + u_{d,t}
```

Where:
- `effort_{d,t}` is the primary effort proxy for domain d in month t.
- `α_d` are domain fixed effects.
- `γ_t` are calendar-month fixed effects.
- `κ_{d,t}` is the AI capability index.
- `X_{d,t}` includes platform-maturation controls, language coverage, baseline trend.
- Standard errors clustered at the domain level.
- Sample: all domain-months with complete data.

The coefficient β is interpreted via the structural step below.

### 4.2 Structural elasticity recovery

Given β̂ from the reduced form, we compute:

```
ε̂ = β̂ / [Δlog(MB)/Δκ]
```

Where the denominator is computed from the AKO model's first-order condition under a calibrated baseline value of σ⁻² + λ_I·e (the agent's prior precision plus private learning component). The default calibration is σ⁻² + λ_I·e = 1.0 (interpretable as the agent's pre-AI signal-to-noise being unity). Sensitivity analyses report ε̂ over the range [0.1, 10.0] for this calibration.

### 4.3 Instrumental variables (SECONDARY)

We instrument κ_{d,t} with the **technical-frontier capability index**: the maximum benchmark performance achieved by any frontier model at time t restricted to capabilities relevant for domain d, regardless of adoption. This isolates capability-driven variation from selection-driven adoption.

```
First stage: κ_{d,t} = π · TFCI_{d,t} + α_d + γ_t + e_{d,t}
Second stage: log(effort_{d,t}) = β · κ̂_{d,t} + α_d + γ_t + u_{d,t}
```

We report the Kleibergen-Paap rk Wald F statistic. We reject if F < 10.

### 4.4 Synthetic control for sharp shocks (SECONDARY)

For the November 2022 ChatGPT release — a global sharp shock — we use the synthetic control method (Abadie, Diamond, Hainmueller 2010) to construct a counterfactual effort trajectory for each domain from a weighted combination of less-AI-exposed comparison domains.

The donor pool consists of any domain where the AI capability index in November 2022 was below the median across all measured domains. The treatment effect is the average gap between observed and synthetic effort over the 24 months post-shock.

### 4.5 Within-developer panel (EXPLORATORY)

For domains where individual-level data is available (Stack Overflow user histories, GitHub user activity), we estimate ε at the individual level using a fixed-effects panel:

```
log(effort_{i,t}) = α_i + γ_t + β · κ_{d(i),t} + u_{i,t}
```

This is labeled exploratory because individual-level data has selection and attrition issues that the aggregate analysis avoids.

## 5. Pre-Specified Robustness Checks

These are mandatory regardless of headline results.

1. **Placebo test on pre-AI period.** Re-run the primary specification using only data from January 2018 to June 2021, with a "placebo treatment" date assigned at random within that window. Repeat 1,000 times. Headline result must be outside the 95% range of placebo distributions.

2. **Alternative effort proxy.** Re-run the primary specification with each domain's secondary proxy. Report all results in the specification table.

3. **Alternative capability index components.** Re-run with each of the three capability components in isolation.

4. **Donut DiD.** Drop the 6 months immediately surrounding the ChatGPT shock from the sample. Re-estimate. The estimate should not change qualitatively.

5. **Pre-trend test.** Estimate domain-specific time trends using only pre-AI data. Test whether trends differ significantly between domains. Significant pre-trends are reported transparently in the caveat panel.

6. **Calibration sensitivity.** Report ε̂ for σ⁻² + λ_I·e ∈ {0.1, 0.5, 1.0, 2.0, 5.0, 10.0}.

7. **Domain leave-one-out.** Re-estimate dropping each domain in turn. Report distribution of estimates.

8. **Aggregation level.** For domains with both individual and aggregate data, compare estimates.

## 6. Stopping Rules and Multiple Testing

- We test eight domains. With Bonferroni correction at family-wise α = 0.05, individual-domain α = 0.00625.
- We report both Bonferroni-corrected and uncorrected p-values for transparency.
- We do not stop the analysis early. All eight domains are analyzed even if the first three yield large effects.
- We do not add domains after starting analysis without an amendment.

## 7. Reporting Commitments

- We will publish the full specification table for every domain regardless of result direction.
- We will publish all bootstrap distributions, not just summary statistics.
- We will publish raw and intermediate datasets at each release.
- We will publish all code under MIT license at github.com/[ORG]/keo.
- We will publish a working paper draft at month 14 regardless of results.
- We will share preliminary results with the original AKO authors at month 6 and month 12.
- We will offer the original authors the opportunity to write a companion piece responding to our findings before public release.

## 8. Amendments

Amendments to this document require:
- A written justification posted to `docs/decisions/`.
- Sign-off from PI and Econometrician.
- Update to the OSF pre-registration with a new version.
- Disclosure in the working paper of all amendments and dates.

Amendments do not invalidate the project. Hidden amendments do.
