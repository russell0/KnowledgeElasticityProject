# ADR 0005 — Quarterly publishing cadence (amendment candidate)

**Date.** 2026-04-29 · **Status.** Proposed (would amend pre-registration)

## Context

The original proposal implies monthly refresh. Most upstream sources
publish on monthly-to-annual cadences; sub-quarterly refresh has no
information value and inflates infrastructure cost. See
`lean-keo-shortcuts.md`.

## Decision (proposed)

Publish quarterly. Re-estimate quarterly. Tag and DOI each release.
Match cadence to data, not calendar.

If accepted by PI + econometrician, this becomes a formal amendment to
`PRE_REGISTRATION.md` and is disclosed in the working paper.

## Consequences

- Reduces ingestion + compute costs ~3–4×.
- Strengthens reproducibility (snapshot DOIs per release).
- Shifts the dashboard from "live" framing to "instrument with periodic
  releases" framing — appropriate for the audience.
