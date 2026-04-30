# GitHub Archive

Source: BigQuery public dataset `githubarchive:day.*`. We extract monthly
aggregates only; we never redistribute raw events.

License: project-specific; anyone with a Google Cloud account can read.
Cost: ~$200/mo bounded by per-project daily quotas.
Cadence: daily upstream; we re-extract monthly.

Aggregations: monthly commit counts by language (top 50), monthly README/
documentation commits, monthly PR + review counts, monthly issue counts,
monthly novel-bug-report counts.

Cost guards: dry-run before each query; refuse to execute &gt; $10 without
explicit override.
