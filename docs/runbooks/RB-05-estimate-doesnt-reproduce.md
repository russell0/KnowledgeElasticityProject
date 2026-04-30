# RB-05 — Estimate doesn't reproduce (ALWAYS sev-1)

`make reproduce ESTIMATE_ID=…` produces output disagreeing with published.
This is the most serious issue KEO can have. Reproducibility is our
central credibility claim.

## Triage

- Reproduce the reproduction failure. Document exact diff.
- Same code SHA? Same data version? Same container?
- Whichever differs is the bug.

## Fix

- Original wrong → public correction event. Update published estimate.
  Disclose in CHANGELOG and via status page.
- Current run wrong → fix drift. Re-publish original.

Mandatory blameless post-mortem.
