# KEO Implementation Prompts — Master Index

This directory contains the complete set of prompts for implementing the **Knowledge Elasticity Observatory** (KEO) end-to-end using Claude Code, Cursor, or any capable AI coding agent. The prompts are organized for sequential execution by phase, with cross-cutting module specs and operational documents that apply throughout.

## How to use this prompt suite

### For Claude Code

1. **Initialize the project.** Drop these files into your repository at the paths suggested below. The first one is non-negotiable: `00_CLAUDE.md` is read at the start of every Claude Code session and governs everything else.

2. **Match files to repo paths:**
   ```
   00_CLAUDE.md             →  CLAUDE.md
   01_DESIGN_SYSTEM.md      →  DESIGN_SYSTEM.md
   02_PRE_REGISTRATION.md   →  PRE_REGISTRATION.md
   03–08 (phases)            →  docs/prompts/phase-N.md  (or use as the prompt body for one Claude Code session per phase)
   09–14 (modules)           →  docs/prompts/module-*.md (loaded when working in the relevant area)
   15–20 (cross-cutting)     →  docs/prompts/*.md
   ```

3. **Per-session pattern.** Claude Code automatically reads `CLAUDE.md`. For each phase or module, paste the relevant prompt as the initial user message ("Implement Phase 1 per `docs/prompts/phase-1.md`"). The agent will plan, execute, and PR.

4. **Iterate with the user (you).** These prompts are detailed but not omniscient. The agent will hit decision points where it needs your input. The prompts are written to make those decision points explicit (notice the "Stop. Ask." instructions throughout).

### For other AI coding agents

The prompts are agent-agnostic Markdown. Adapt where needed:
- **Cursor:** drop `00_CLAUDE.md` content into Cursor Rules or `.cursorrules`. Use phase prompts as task descriptions.
- **Aider / Continue / others:** load `00_CLAUDE.md` as a system prompt. Reference module prompts as context when working in the relevant directory.

### For human contributors

Read the same documents in the same order. They're written to onboard humans and AIs identically.

## Reading order

### Always-on (read at the start of every session)

1. **`00_CLAUDE.md`** — The operating manual. North star, repo layout, engineering standards, agent operating rules.

### Reference (read when relevant area is touched)

2. **`01_DESIGN_SYSTEM.md`** — Visual and editorial language. Read whenever working on UI or any human-facing surface.
3. **`02_PRE_REGISTRATION.md`** — Locked identification strategy. Read before touching econometric specifications.

### Phase prompts (executed in order)

4. **`03_PHASE_1_FOUNDATION.md`** — Months 1–3. Monorepo skeleton, infrastructure, first ingester, end-to-end wiring.
5. **`04_PHASE_2_FIRST_DOMAIN.md`** — Months 4–6. Software engineering domain analysis end-to-end.
6. **`05_PHASE_3_DASHBOARD_LAUNCH.md`** — Months 7–8. Public dashboard goes live with two domains.
7. **`06_PHASE_4_DOMAIN_EXPANSION.md`** — Months 9–12. Three more domains, expert assessment system, cross-domain comparison.
8. **`07_PHASE_5_FULL_COVERAGE.md`** — Months 13–18. Final three domains, working paper, NBER submission.
9. **`08_PHASE_6_REFINEMENT.md`** — Months 19–24. Peer review response, sustainability planning, v1.0 release.

### Module prompts (loaded when working in that module)

10. **`09_MODULE_INGESTION_ADAPTER.md`** — Pattern for any data-source adapter.
11. **`10_MODULE_DBT.md`** — dbt model conventions and layered architecture.
12. **`11_MODULE_ESTIMATION.md`** — Econometric pipeline. The most critical module spec.
13. **`12_MODULE_FRONTEND.md`** — Next.js 15 + design system implementation.
14. **`13_MODULE_API.md`** — FastAPI service conventions.
15. **`14_MODULE_INFRASTRUCTURE.md`** — Terraform, AWS, deployments, DR.

### Cross-cutting (apply to all work)

16. **`15_TESTING_STRATEGY.md`** — Test types, coverage thresholds, CI gates.
17. **`16_OPERATIONS_RUNBOOKS.md`** — On-call, severity levels, top-10 failure modes.
18. **`17_DATA_GOVERNANCE.md`** — Licensing, privacy, retention, public releases.
19. **`18_SECURITY.md`** — Threat model, defense layers, incident response.
20. **`19_OPEN_SCIENCE.md`** — Pre-registration discipline, replication packages, publication.
21. **`20_EDITORIAL_AND_VOICE.md`** — Writing standards across all surfaces.

## Architecture summary

```
┌─────────────────┐  ┌─────────────────┐  ┌─────────────────┐
│  Ingestion      │  │  Normalization  │  │  Analytics      │
│  (Prefect)      │─▶│  (dbt + DuckDB) │─▶│  (Python + R)   │
└─────────────────┘  └─────────────────┘  └─────────────────┘
        │                    │                     │
        ▼                    ▼                     ▼
   ┌─────────┐          ┌─────────┐           ┌─────────┐
   │ S3 raw  │          │PostgreSQL│           │ MLflow  │
   │immutable│          │ (panels) │           │estimates│
   └─────────┘          └─────────┘           └─────────┘
                              │                     │
                              └────────┬────────────┘
                                       ▼
                              ┌────────────────┐
                              │   FastAPI      │
                              │   (read API)   │
                              └────────────────┘
                                       │
                                       ▼
                              ┌────────────────┐
                              │   Next.js 15   │
                              │   Dashboard    │
                              └────────────────┘
```

**Stack (locked):**
- Orchestration: Prefect 3
- Transformation: dbt-core (DuckDB)
- Storage: PostgreSQL 16 (RDS), DuckDB (analytics), S3
- Analytics: Python (statsmodels, linearmodels, doubleml) + R (fixest)
- API: FastAPI + Pydantic v2
- Frontend: Next.js 15 + TypeScript + Observable Plot + Tailwind
- Infra: AWS us-east-1, Terraform, ECS, OIDC for CI
- Observability: Grafana + Prometheus + Sentry

## Eight domains (stable, never reorder)

| ID | Domain |
|----|--------|
| `swe` | Software Engineering |
| `math` | Mathematics |
| `stats` | Statistics & Data Science |
| `med` | Medicine |
| `law` | Law |
| `acad` | Academic Research |
| `enc` | Encyclopedic Knowledge |
| `cs` | Customer Support |

## What this suite does NOT include

- **Specific code.** The prompts describe contracts, conventions, and acceptance criteria. The agent generates the code.
- **Project management.** Sprint planning, backlog grooming, prioritization within a phase — humans do that.
- **Strategic decisions.** "Should we add a 9th domain?" "Should we accept this peer-review concession?" — those are PI calls.
- **Personnel decisions.** Who to hire, who to fire, who reviews what — humans.
- **Stakeholder relationships.** Engaging with AKO authors, advisory board, funders — humans.

## What this suite IS for

A complete operational specification that lets an AI coding agent (or a small human team) execute the entire 24-month KEO project with confidence about: the architecture, the code conventions, the testing standards, the deployment procedures, the data handling, the publication process, and the editorial voice — without needing to ask the PI for clarification at every step.

## Caveats and assumptions

1. **The PI remains in the loop.** These prompts assume the PI (Russell Hanson) reviews PRs, signs off on phase completions, approves amendments to pre-registration, and handles all stakeholder communication. The prompts do not authorize the agent to act unilaterally on these decisions.

2. **Pre-registration is dated and locked at project start.** Several prompts reference "after pre-registration is signed." This refers to the moment after `02_PRE_REGISTRATION.md` is filled with the actual locking date and OSF DOI, signed by the named parties, and posted publicly. Code work that touches pre-registered specifications must wait until that happens.

3. **The hiring plan is real.** The prompts assume the team described in the proposal exists by phase 2 (PI + senior research engineer + econometrician at minimum). A solo PI cannot execute this project on the proposed timeline; the prompts implicitly assume the team is staffed.

4. **Costs are real.** The infrastructure budget in `14_MODULE_INFRASTRUCTURE.md` is the realistic operating cost. If funding is below the proposal's headline range, scope must shrink before phase 1 begins (fewer domains, slower cadence, less infra redundancy).

5. **Results are unpredictable.** The most likely outcome is that ε < 4 in all eight domains. The prompts treat this as a first-class result to be communicated honestly and publicly. Operators should resist any pressure to reframe negative results as positive.

## Quick start for the agent's first phase

```
You are Claude Code working on the Knowledge Elasticity Observatory.

Read in this order:
  1. CLAUDE.md (the operating manual)
  2. DESIGN_SYSTEM.md (skim)
  3. PRE_REGISTRATION.md (read in full)
  4. docs/prompts/phase-1.md (your task for this session)

Then plan your approach, ask any clarifying questions, and begin executing
phase 1's success criteria one by one. Open PRs as you go. Stop at any
ambiguity rather than guessing.
```

That's it. Hand the agent the prompts. Stay in the loop. Build the observatory.

---

**Document version:** 1.0
**Last updated:** April 27, 2026
**Maintained by:** Russell Hanson, PhD
**License:** CC BY 4.0 — fork, adapt, improve.
