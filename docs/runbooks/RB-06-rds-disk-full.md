# RB-06 — RDS disk fills up

Storage alarm; writes failing. Identify largest tables via
`pg_database_size`. Short term: gp3 expansion (no downtime). Medium term:
archive old data, partition.
