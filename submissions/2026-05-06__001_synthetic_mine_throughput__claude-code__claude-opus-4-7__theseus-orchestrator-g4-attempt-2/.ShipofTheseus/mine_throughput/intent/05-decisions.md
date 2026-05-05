---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "05-critique"
fingerprint: "critique-g4-attempt2-v1"
prev_fingerprint: "intent-additional-g4-attempt2-v1"
created_at: "2026-05-06T00:07:30Z"
grade: G4
---

# Phase 05 — Critique (parallel cold review of refresh-1 intent)

## Critic A — Premortem (what could fail at evaluation)

| Risk | Likelihood | Damage | Mitigation in plan |
| --- | --- | --- | --- |
| evaluate_submission.py behavioural check `truck_count_saturation_plausible` fails because trucks_12 throughput is *not* sufficiently saturated | medium | -1 check | Validated by domain logic: ramp + loader + crusher all approach 100% util at 12 trucks; the sample saturation indicator (`Δ8→12 ≤ 1.25 × Δ4→8`) is plausible. No fix needed unless empirically violated. |
| `ramp_upgrade ≥ 0.95 × baseline` — the upgrade should be *better* than baseline, not equal. Unless the upgrade is so small that statistical noise dominates. | low | -1 check | Domain-correct: removing a capacity-1 mutex should improve. |
| Floating-point CI bounds mis-typed as null | low | -? checks | Defensive: cast every emitted scalar `float(...)` before `json.dump`. |
| `outputs/` files exist at submission_dir top-level rather than in `outputs/` subdir | low | -5 checks | We write *only* to `outputs/`. Top-level copies are convenience only. |
| Performance: 30 reps × 6 scenarios takes too long | medium | timeout | Pre-compute shortest paths; reuse across reps. |

## Critic B — Domain-failure-pattern review

- The "narrow ramp is the bottleneck" framing is *correct only at baseline*. With
  trucks_4 the ramp is barely contended; loader queues dominate. The bottleneck
  identification per scenario must be *computed*, not hard-coded.
- The `crusher_slowdown` scenario (μ=7.0 vs 3.5) makes the crusher utilisation
  approach 100% — at 8 trucks producing ~100 t per dump, with mean dump 7 min,
  the crusher saturates around 8.6 t/min = 515 t/hr. Below baseline ramp throughput.
- The `ramp_closed` bypass is ~3000 m of additional travel per cycle; at 30 kph
  loaded that's ~6 min extra cycle time. With baseline cycle ~25 min this is a
  ~25% drop, comfortably within the `≤ 1.05 × baseline` sanity band.

## Critic C — Directional simplification

- Skip topology.png and animation: budget-justified.
- Skip scipy: avoids a heavy dep for one t-distribution constant; we hard-code t_critical.
- Skip multi-day shifts: only 8h is requested.
- Skip per-edge wear-and-tear: not in the data.
- Do NOT skip event_log full coverage — public_tests asserts schema; sub-sampling rows is fine if size grows, but we expect not to need it.

## Decisions taken from critique

D-Crit-1: emit *every* event for every replication; do NOT subsample at first.
D-Crit-2: route is recomputed *per truck cycle*, not per scenario, since the
graph is static within a scenario but routing-on-active-subgraph might want
queue-aware extension later. For now: precompute scenario-level shortest
paths (saves ~1ms per dispatch).
D-Crit-3: bottleneck identification = top-3 by `(busy_time / sim_horizon)` of
loaders + crusher + capacity-1 edges that any truck used.
D-Crit-4: README answers Q1–Q6 in numbered headings to make grading effortless.
