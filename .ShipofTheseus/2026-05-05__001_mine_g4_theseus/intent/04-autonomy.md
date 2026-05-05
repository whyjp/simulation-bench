---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "04"
phase_name: autonomy
grade: G4
fingerprint: "P04-autonomy-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-answers-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:04:45Z"
autonomy_level: "0-intervention except security-secrets"
---

# Phase 04 — Autonomy policy

User-stated: **0-intervention**. The only exception is the universal security guard (real secret being committed to git) — never triggered here because no secrets are produced.

## Autonomous decisions taken without user interrupt (logged here for audit)

| Decision | Choice | Reason |
| -------- | ------ | ------ |
| D1 dispatch policy | `nearest_available_loader` w/ tie-break shortest_expected_cycle | baseline.yaml dictates |
| D2 routing | shortest-time (Dijkstra on edge time = distance / speed × loaded factor) | baseline.yaml `routing.objective: shortest_time` |
| D3 capacity-1 edge model | `simpy.Resource(capacity=1)` per directed edge listed with `capacity: 1` (E03_UP, E03_DOWN, E05_TO_CRUSH, E05_FROM_CRUSH, E07_TO_LOAD_N, E07_FROM_LOAD_N, E09_TO_LOAD_S, E09_FROM_LOAD_S) | data + prompt §"capacity-constrained road segments are resources" |
| D4 stochastic distribution | truncated normal (μ, σ) for load/dump from CSV; travel-time noise via lognormal cv=0.10 from baseline.yaml | baseline.yaml `stochasticity` block |
| D5 ramp_closed reroute | networkx removes E03_UP+E03_DOWN; alternative is J2 → J7 → J8 → J4 (bypass); raise RouteNotFound if no path | scenario doc + invariant I5 |
| D6 truck count selection | first `truck_count` rows of trucks.csv | cold reader §e |
| D7 confidence interval | t-CI95 via `scipy.stats.t.interval(0.95, n-1, mean, sem)` | standard practice |
| D8 multiverse width | width=3 (budget fallback from 7) | HARD-RULE 9.f budget-aware |
| D9 sprint cap | 6 sprints (axis trinity 2/2/2) | HARD-RULE 9.g |
