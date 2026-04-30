# ADR 0004 — Synthetic data drives the funding-demo build

**Date.** 2026-04-29 · **Status.** Accepted (preview build only)

## Context

The 24-month proposal calls for real ingestion across nine sources
totaling several TB. Standing this up before the project is funded would
defeat the purpose. But a funding pitch needs something runnable.

## Decision

Ship a synthetic-but-realistic monthly panel (`scripts/generate_synthetic_data.py`)
that drives every downstream component end-to-end. Synthetic data is
deterministic from a seed and calibrated so the estimator recovers
plausible ε̂ values. Every API response and every dashboard surface
carries `data_provenance: synthetic` and a banner.

When real ingestion lands, the synthetic panel is replaced; no code
downstream changes.

## Consequences

- The funding demo is fully operational: `make seed && make dev`.
- We are explicit (in `FUNDING_DEMO.md` and the dashboard banner) about
  the data being synthetic. No risk of misrepresentation.
- This decision applies only to the v0.1 build. It is *not* an
  endorsement of synthetic data in published estimates.
