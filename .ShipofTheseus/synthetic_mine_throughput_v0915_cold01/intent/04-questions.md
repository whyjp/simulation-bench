---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-questions
fingerprint: sha256:q04-v0915-cold01
prev_fingerprint: sha256:cr03-v0915-cold01
created_at: 2026-05-04T11:16:30Z
---

# Phase 04 — User questions (only interrupt point)

The user delivered the harness invocation with a pre-baked benchmark task. The phase 04 questions below are the harness-mandated checklist; answers are pre-mapped from the user's invocation and the benchmark's `prompt.md`.

## Q-G1: Grade

Which grade fits this task?
- (a) Trivial (G1) — single-file edit
- (b) Simple (G2) — one feature, one module
- (c) Standard (G3) — multi-module with statistical analysis ✓
- (d) Complex (G4) — multi-day or critical infra
- (e) Critical (G5) — life-/safety-critical

## Q-D1: Output destination

Where should the model artefacts land?
→ `submissions/<taxonomy>/outputs/`

## Q-D2: Tooling

What language and packages?
→ Python 3.13, simpy, numpy, pandas, scipy, networkx, pyyaml, matplotlib (optional), pytest

## Q-D3: Stochasticity

How should random behaviour be implemented?
→ Seedable per (scenario, replication) with multi-stream `numpy.random.default_rng()`

## Q-D4: Reproduction

Must the run be bit-stable?
→ Yes, per-(scenario, replication) seed must yield identical outputs across runs.

## Q-D5: Scenarios

Must all six scenarios be exercised at 30 replications each?
→ Yes, per the prompt.

## Q-D6: Routing

Choose routing logic.
→ Shortest-time Dijkstra over the directed graph rebuilt per scenario.

## Q-D7: Dispatching

Choose dispatching policy.
→ Nearest-available-loader by `expected (path_time + queue_wait)` with tie-break shortest-expected-cycle-time. (Matches `baseline.yaml` `dispatching.policy: nearest_available_loader`.)

## Q-D8: Visualisation

Should I attempt animation/topology PNG?
→ Optional. Will skip animation; correctness > polish per the prompt's closing note.

## Q-D9: Predecessor reuse

Can the v0914 source be lifted?
→ No (cold-mode flag is set). Only file *structure* and the public scorecard were inspected.
