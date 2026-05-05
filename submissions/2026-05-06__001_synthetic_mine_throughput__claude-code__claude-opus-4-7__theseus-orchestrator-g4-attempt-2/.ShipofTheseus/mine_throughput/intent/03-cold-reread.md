---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "03-cold-reread"
fingerprint: "cold-reread-g4-attempt2-v1"
prev_fingerprint: "intent-review-g4-attempt2-v1"
created_at: "2026-05-06T00:03:00Z"
grade: G4
---

# Phase 03 — Cold re-read

A reader who only sees `prompt.md`, `data/*.csv`, and `data/scenarios/*.yaml`,
without seeing the intent doc, would build the following minimal mental model:

1. There is one ore source initially intended (the prompt names "ore loading
   point" repeatedly), but the data has *two* (`LOAD_N`, `LOAD_S`). The dispatch
   policy must therefore be a **choice** — `nearest_available_loader` per the
   baseline scenario YAML, or fixed assignment, or queue-aware. The cold reader
   would notice that the baseline YAML *already specifies* the policy.
2. There is one dump destination (`CRUSH`); `WASTE` exists but the prompt calls
   ore throughput to the crusher the headline metric. Waste haulage is not
   modelled.
3. The narrow ramp `E03_UP/E03_DOWN` (capacity=1, max_speed_kph=18/22) is
   explicitly called the "intended transport bottleneck" in the metadata.
   This is the dominant constraint in the baseline.
4. `ramp_closed` is a hard test of the routing layer: with `E03_UP` and
   `E03_DOWN` removed, a truck starting at PARK must reach `LOAD_N` or `LOAD_S`
   and `CRUSH` via the bypass `J1 → J2 → J7 → J8 → J4` then onward. The cold
   reader would verify the bypass reachability before coding.
5. The prompt says "If a route is impossible because of the topology, the model
   should fail clearly rather than silently producing misleading results."
   This is a hard constraint: defensive routing.
6. The output contract is *very explicit* about CSV columns and JSON keys, and
   the public_tests assert the minimum schema. This is the place a small slip
   (snake_case vs camelCase, missing key) would cost the most.

## Cold re-read deltas vs intent

- The intent file does not explicitly state the dispatch policy decision is
  *taken from the YAML*. The cold reader's reading agrees: we will read
  `dispatching.policy` from the scenario YAML and implement
  `nearest_available_loader` with `shortest_expected_cycle_time` tie-break.
- The intent file does not call out that the bypass adds *real distance* for
  closed-ramp scenario, so the magnitude of the throughput drop is not
  obvious a priori. The cold reader's model would predict 30–50% throughput
  reduction. Recorded as a phase 05 critique input.
- The cold reader notes that `LOAD_N` is *closer* but *slower* (μ=6.5 min) and
  `LOAD_S` is *further* but *faster* (μ=4.5 min). With nearest-available
  dispatch only, this geometry produces a load imbalance — nearest does not
  account for service time. This is a real interpretation choice, not a bug.

## No reflexive contradictions found.

Phase 04 may proceed.
