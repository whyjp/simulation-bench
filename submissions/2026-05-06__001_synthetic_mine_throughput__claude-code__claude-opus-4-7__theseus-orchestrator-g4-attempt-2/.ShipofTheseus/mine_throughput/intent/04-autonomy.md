---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "04-autonomy"
fingerprint: "autonomy-g4-attempt2-v1"
prev_fingerprint: "answers-g4-attempt2-v1"
created_at: "2026-05-06T00:04:45Z"
grade: G4
---

# Phase 04 — Autonomy decisions (D1..D9)

| ID | Decision | Choice | Justification |
| --- | --- | --- | --- |
| D1 | Replications per scenario | 30 | Prompt says "≥30". 30 fits the 45-min budget. |
| D2 | Dispatch policy | nearest_available_loader; tie-break shortest_expected_cycle_time | Read from baseline YAML. |
| D3 | Routing | Dijkstra on expected travel time on the active subgraph | Honours `routing.objective: shortest_time` from YAML. |
| D4 | Stochastic distribution | Truncated normal (clamp at 0.1 min) | YAML stipulates `normal_truncated`; clamp avoids zero/negative durations. |
| D5 | Travel noise CV | 0.10 | From baseline YAML `stochasticity.travel_time_noise_cv`. |
| D6 | Edge capacity | Per-direction SimPy Resources for capacity ≤ 1 | Data already separates directions; no head-on modelling. |
| D7 | Event-log scope | All events, all replications (no sub-sample) | Clearer audit trail; size check at gate phase. |
| D8 | Seed derivation | `base + 10000 * scenario_index + replication_index` | Collision-free across inherited scenarios. |
| D9 | Optional artefacts | Skip topology.png + animation | 45-min budget prioritises correctness. |
| D10 | Confidence-interval method | Two-sided t-distribution, df=29, 95% (≈ t_critical 2.045) | Standard small-sample CI; n=30. |
| D11 | Cycle-completion definition | Truck "cycle" = dispatch → next dispatch (or shift end). Throughput counted only on dump_end events with `time_min < 480`. | Avoids over-counting partial cycles and matches "completed dump events" prompt wording. |
| D12 | Capacity-1 lane occupation | Truck holds the edge Resource for the *entire* travel duration (`distance_m / speed`), released only after arrival. | Models lane-level mutual exclusion correctly (vs entry-only). |
