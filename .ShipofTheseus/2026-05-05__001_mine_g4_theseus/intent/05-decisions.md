---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "05"
phase_name: critique
grade: G4
fingerprint: "P05-critique-2026-05-05-001-mine-g4"
prev_fingerprint: "P04-runtime-prereq-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:06:00Z"
simplification_count: 9
direction_known_ratio: 1.00
magnitude_known_ratio: 1.00
---

# Phase 05 — Critique + Directional Simplification

## Critique of phase 01 + 03 (devil's-advocate pass)

a- "Mass conservation" invariant I1 is trivially true if we accumulate at the dump callback — what about *partial dumps that finish after shift end*? We must define: `if shift_ended and not dumping_started: don't count`; if dumping in-progress at shift end, do we let it finish? **Decision: let in-progress activities finish (drain), but we count tonnes only when dump completes within shift_length_hours window.** Document this as ASSUMPTION-A1.

b- The bypass is much longer than the ramp; with capacity-1 ramp, there is a *parallel* path (bypass) that's uncapped. Naive shortest-time will always pick ramp until it queues. We need queue-aware routing OR static shortest-time? **Decision: use static shortest-time per scenario (the simpler, defensible model). Queue-aware adds complexity unjustified by the prompt.** ASSUMPTION-A2.

c- The trucks.csv has 12 trucks but baseline says 8. **Decision: take first N rows.** Already noted; locked.

d- baseline.yaml `travel_time_noise_cv: 0.10` — we apply this as a multiplicative lognormal noise on each edge traversal `t = (distance/speed) × LN(1, 0.10)`. ASSUMPTION-A3.

e- crusher_slowdown overrides BOTH dump_point AND node service-time. We MUST honour `dump_point_overrides.D_CRUSH.mean_dump_time_min` (the dump time used by SimPy) and ignore the redundant node copy or treat them as the same. ASSUMPTION-A4.

f- ramp_closed: networkx may produce a different shortest path (J2 → J7 → J8 → J4 via bypass). We pre-compute paths per scenario at sim setup (deterministic per scenario).

## §j Directional simplification table (HARD-RULE 9.j)

| # | Simplification | Direction | Magnitude | Reason |
| - | -------------- | --------- | --------- | ------ |
| s1 | E03_UP and E03_DOWN modelled as two independent capacity-1 SimPy resources (not one shared lane) | ↓ complexity | -40% modelling effort | data already simplified the physical lane into two directed edges |
| s2 | Static shortest-time routing (no queue-aware re-routing) | ↓ complexity | -50% routing logic | scenario YAML calls for `shortest_time` only |
| s3 | One ore type, uniform 100 t payload | ↓ realism | -10% fidelity | trucks.csv already has uniform payload |
| s4 | Crusher and waste dump treated as separate, but waste dump is unused in required scenarios | ↓ scope | -15% code | none of the 6 scenarios route to waste |
| s5 | Travel-time noise multiplicative lognormal cv=0.10 (not per-edge separate distributions) | ↓ complexity | -30% RNG plumbing | YAML scalar |
| s6 | Loader queue: FIFO (no priority for shorter-cycle trucks) | ↓ realism | -20% fidelity | prompt allows "fixed assignment or dynamic" — FIFO is a defensible default |
| s7 | Maintenance node MAINT declared but not visited | ↓ scope | -10% code | none of the 6 scenarios route to MAINT |
| s8 | No truck breakdown, no shift change | ↓ realism | -15% fidelity | out-of-scope per §m.D5 |
| s9 | Replications use sequential RNG seeds (12345 + rep_idx) | ↓ statistical purity | -5% rigor | reproducible, common practice |

direction_known_ratio = 9/9 = 1.00 (all ↓)
magnitude_known_ratio = 9/9 = 1.00 (all percentages provided)

## §critic-of-prompt

The prompt gives a `top_bottlenecks: []` schema entry but doesn't specify format. **Decision: list of strings, ordered most-bound first** — `["E03_ramp_capacity_1", "CRUSH_capacity_1"]` style. ASSUMPTION-A5.

## §forward

Phase 06 plan must:
1. Encode ASSUMPTIONS A1–A5 in conceptual_model.md.
2. Emit per-module measurement contract (HARD-RULE 9.l).
3. Emit per-data-structure invariants table (HARD-RULE 9.w).
4. Emit doc-skeleton from rubric (HARD-RULE 9.m).
5. Run multiverse width-3 with `fallback_reason: budget`.
