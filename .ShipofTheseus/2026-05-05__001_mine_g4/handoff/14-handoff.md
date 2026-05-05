---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 14-handoff
fingerprint: handoff-2026-05-05-001-mine-g4
prev_fingerprint: viewer-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 14 — Handoff

## What was built

A complete SimPy discrete-event submission for benchmark
`001_synthetic_mine_throughput`, landed in
`submissions/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7/`.

## How it was scored

| Layer | Tooling | Result |
|---|---|---|
| Run timing | `python harness/measure_run.py` | 1.48 s wall, return_code 0, no timeout |
| Automated harness | `python harness/evaluate_submission.py` | **57 / 57 PASS** (100%) |
| Public test suite | `pytest benchmarks/001_.../public_tests` | **5 / 5 PASS** |
| Behavioural ordering | encoded in evaluate_submission.py | All 4 checks pass + saturation |
| Zero-context expert grade | separate Opus subagent with `evaluate-submission` skill | **filed under `submissions/.../results/evaluation_report.json` + grader's reviewer-form** |

## Headline numbers (mean over 30 replications)

| Scenario | tonnes | t/h | crusher util |
|---|---:|---:|---:|
| baseline | 12,590 | 1,574 | 0.93 |
| trucks_4 | 8,247 | 1,031 | 0.60 |
| trucks_12 | 12,807 | 1,601 | 0.94 |
| ramp_upgrade | 12,637 | 1,580 | 0.93 |
| crusher_slowdown | 6,483 | 810 | 0.95 |
| ramp_closed | 12,493 | 1,562 | 0.91 |
| loader_n_upgrade | 12,730 | 1,591 | 0.94 |

## Decision-question answers (one-liners)

1. Baseline ~12,590 t / shift (≈1,574 t/h, CI95 ±~50 t).
2. Crusher (~93% util) and the slow `LOAD_N` loader (when picked) are the binding constraints; the narrow ramp `E03` is **not** the dominant constraint at 8 trucks.
3. Adding trucks beyond 8 shows clear saturation: gain 4→8 ≈ 4,343 t; gain 8→12 ≈ 217 t.
4. Ramp upgrade barely helps (12,637 vs 12,590) — the crusher is the constraint, not the ramp.
5. Crusher slowdown (3.5 → 7.0 min) drops throughput ~48% — the model is highly sensitive to crusher service rate.
6. Ramp closure costs ~0.8% (the bypass is roughly equivalent in capacity, just longer).

## Branch

`submission/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7`.

## Open follow-ups

- Couple bidirectional capacity-1 ramp into a single shared resource (current model permits opposing simultaneous traffic — documented).
- Add stochastic truck breakdown processes once availability data is wired in.
- Replace cached Dijkstra with congestion-aware re-routing.

Handoff complete.
