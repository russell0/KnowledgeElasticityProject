# RB-04 — An ingestion adapter is failing

Read Prefect run logs. Classify: transient (retry) / auth (rotate creds) /
schema change (update parser) / source unavailable (file issue, status
page if material).

If schema changed, update `docs/data_sources/<source>.md` and CHANGELOG.md.
