# GitHub Archive adapter (skeleton)

Source: BigQuery public dataset `githubarchive:day.*`.
Phase: built in phase 2 of the proposal — see `docs/prompts/04_PHASE_2_FIRST_DOMAIN.md` §2.2.
License: project-specific (anyone with a Google Cloud account can read).
Cost: ~$200/mo (bounded by per-project daily quotas; see `cost.py` once implemented).

The adapter executes parameterized SQL against `githubarchive:day.*` to extract:
- monthly commit counts by language (top 50);
- monthly README/documentation commit counts;
- monthly PR + review comment counts;
- monthly issue counts;
- monthly novel-bug-report counts (issues opened that aren't closed within 24h).

Cost guards: dry-run before each query; refuse to execute &gt; $10 without explicit override.
