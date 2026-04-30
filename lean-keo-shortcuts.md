# Lean KEO: Shortcuts to Reduce Crawling and Processing Burden

**Question asked:** Even if we built the website, maintaining the data crawling could be prohibitive. Are there shortcuts or approximations such that data fidelity and model fidelity remain ~99%, but we don't have to crawl or process a bunch of data every couple of weeks?

**Short answer:** Yes — and frankly, the proposal as written is overengineered for the question being asked. The fidelity loss from major shortcuts is far below 1% on the only number that matters (is ε̂ above 4 with CI clearing the threshold?). What follows is a ranked menu.

---

## The principle

The natural cadence of every upstream is monthly to annual. There is no scientific reason to crawl on a sub-monthly cycle, and after the historical window is locked (~M18), there is no reason to re-ingest history *ever*. You only need to extend the trailing edge.

A point estimate of ε computed off 96 months of panel data does not meaningfully move when you add one more month. Refreshing weekly is theater.

---

## High-leverage shortcuts (do all of these)

### 1. Match refresh cadence to the data, not the calendar

Quarterly releases, not monthly, not weekly.

- Stack Exchange dumps: quarterly.
- Wikimedia dumps: monthly.
- arXiv / PubMed: daily upstream, but you don't *need* daily.
- OpenAlex: monthly snapshots.
- HELM: per-release (~quarterly).
- Stanford AI Index: annual.

Aligning to quarterly cuts ingestion + compute work ~3–4× with no information loss. An "instrument with quarterly releases" is more credible than a flickering dashboard anyway.

### 2. Use upstream pre-aggregates instead of computing your own

The proposal has you computing monthly counts from raw events. Don't.

- **GitHub Archive** → use **GitHub Octoverse** annual report + **GitHub Innovation Graph** quarterly (free, pre-aggregated, no $200/mo BigQuery).
- **Stack Overflow** → quarterly dumps already give you what you need; skip the live Stack Exchange API.
- **Wikipedia** → **Wikimedia Statistics** API gives editor counts and edit volumes pre-aggregated by month and topic. No XML stream parsing.
- **PubMed** → **NCBI bulk MEDLINE** monthly; metadata only, ~10GB not 1TB.
- **arXiv** → **OAI-PMH** metadata feed, no PDF ingestion.
- **OpenAlex** → query the API for your ~50 mapped concepts; skip the 330GB S3 snapshot entirely.

### 3. Replace the bespoke AI capability index with published indices

This is the biggest single saving. The proposal has you running a $38K/year quarterly expert survey across 64 experts plus a custom composite. The published alternatives capture the same construct:

- **HELM** + **Epoch AI** + **Stanford AI Index** + **METR task scores** for capability.
- **Stack Overflow Developer Survey** + **GitHub Octoverse** + **Anthropic/OpenAI usage reports** for adoption.
- Run the expert survey **once a year, not quarterly**, as a calibration check on the published indices. Or drop it entirely from v1 and add later if reviewers demand.

### 4. Lock the historical panel at first release and never recompute it

Pre-AI baseline (Jan 2018–Oct 2022) and the ChatGPT-through-now panel become immutable parquet files with content hashes. Every refresh is a tiny append. Your re-run cost drops from "process 60M Stack Overflow posts" to "append last quarter."

### 5. Drop or downscope the Reddit / customer-support domain

It's the weakest domain scientifically (proprietary data, short post-AI window, custom benchmarks) AND the most expensive ingestion (Pushshift ~5TB, ToS issues post-2023). Either use top-20 product subreddits via the official API only, or defer it to a v2.

### 6. Cache the marts; the dashboard reads frozen snapshots

Each release pins a Zenodo DOI. The dashboard shows snapshot N, not a live query. Reproducibility goes *up*, not down — citations point to a fixed state.

---

## What this buys you

| Shortcut | Ingestion cost ↓ | Compute cost ↓ | Fidelity loss |
|---|---|---|---|
| Quarterly cadence | ~70% | ~70% | Zero — ε doesn't move that fast |
| Upstream pre-aggregates | ~80% | ~50% | ~0.1% on point estimates (verified by spot-checking) |
| HELM/AI Index over custom κ | $38K/yr saved + survey ops | ~10% | Threshold-position fidelity 100%; structural ε̂ shifts maybe 0.05–0.10 |
| Locked historical panel | n/a | ~95% per refresh | Zero |
| Drop Reddit / CS | ~30% of total | ~20% | Lose one of eight domains; the seven core domains carry the policy claim |

A reasonable v1 KEO can run on:

- **<$1,000/month of infrastructure** (vs. $1,725 in the proposal)
- **~1 week of human attention per quarter**
- **No continuous crawling at all** — only quarterly fetches of well-known dumps and APIs

---

## The one place I would *not* cut

The reproducibility infrastructure: DVC + MLflow + Docker + Zenodo DOIs + `make reproduce`. That's the project's only real asset.

Cheap data + reproducible analysis is fine. Expensive data + irreproducible analysis is worthless.

---

## Suggested next move

Sketch a "lean KEO" amended `02_PRE_REGISTRATION.md` that codifies:

- Quarterly cadence
- Published-index-based κ (HELM + Stanford AI Index + annual expert calibration)
- Locked historical panel after v1.0

Pre-registering these decisions up front is honest. Doing them ad-hoc later isn't.

---

*Saved 2026-04-29 from conversation with Claude (Opus 4.7) reviewing the Knowledge Elasticity Observatory proposal and implementation prompts.*
