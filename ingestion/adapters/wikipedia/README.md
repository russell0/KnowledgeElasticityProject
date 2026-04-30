# Wikipedia / Wikimedia adapter (skeleton)

Source: Wikimedia full-history dumps and Pageviews API.
Phase: built in phase 4 — see `docs/prompts/06_PHASE_4_DOMAIN_EXPANSION.md` §4.1.
License: CC BY-SA 4.0 (attribution + share-alike honored).
Cadence: monthly (~30 GB compressed dumps).

The adapter streams XML dumps via `lxml.etree.iterparse`, materializes per-month
aggregates per topic, filters bot edits, and writes to PostgreSQL `staging_wikipedia.*`.
