---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: contested-decisions
grade: G4
fingerprint: "P06-contested-2026-05-05-001-mine-g4"
prev_fingerprint: "P05-critique-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:07:00Z"
contested_decision_count: 3
---

# Phase 06 — Contested Decisions (HARD-RULE 9.i input for multiverse axis)

These are the design points where reasonable engineers will disagree. Each universe in `plan/candidates/` picks a *different* answer along these axes.

## CD-1 — Code organisation paradigm

| Position | Description |
| -------- | ----------- |
| (A) domain-first | Truck process is the centerpiece; resources are passive instruments declared inline |
| (B) resource-first | All SimPy resources declared in a registry up front; trucks are consumers with no ambient state |
| (C) event-first | Event log spec drives module structure; processes emit events and resources are derived |

## CD-2 — Path computation strategy

| Position | Description |
| -------- | ----------- |
| (A) per-rep recompute via networkx | Recompute shortest-time path each cycle (handles dynamic edge state) |
| (B) per-scenario precompute | Run Dijkstra once per scenario, cache (PARK→LOAD_N), (PARK→LOAD_S), (LOAD_N→CRUSH), (LOAD_S→CRUSH), (CRUSH→LOAD_*) |
| (C) hand-coded paths | Hard-code the 4 canonical paths (parking→loader→crusher→loader) per scenario in YAML/dict |

## CD-3 — Replication parallelism

| Position | Description |
| -------- | ----------- |
| (A) sequential | Run 30 reps × 6 scenarios in a Python for-loop (~simple, slowish) |
| (B) multiprocessing.Pool | Parallelise reps across cores |
| (C) joblib.Parallel | similar to B but with progress hooks |

## Universe-to-decision mapping

| Universe | CD-1 | CD-2 | CD-3 |
| -------- | ---- | ---- | ---- |
| universe-1 | A domain-first | B per-scenario precompute | A sequential |
| universe-2 | B resource-first | A per-rep recompute | A sequential |
| universe-3 | C event-first | C hand-coded | B multiprocessing |

These three universes will be tournament-graded in `plan/tournament.md`. For 45-min budget, universe-1 is the leading candidate (simple, sequential, precomputed paths) — but the tournament will confirm this with shadow-grade.
