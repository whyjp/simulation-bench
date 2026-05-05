---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "02-intent-review"
fingerprint: "intent-review-g4-attempt2-v1"
prev_fingerprint: "intent-mine-throughput-g4-attempt2-v1"
created_at: "2026-05-06T00:02:00Z"
grade: G4
---

# Phase 02 — Intent review

## Soft-spots in 01-intent.md

| # | Soft-spot | Severity | Resolution route |
| --- | --- | --- | --- |
| R1 | Capacity-1 ramp `E03_UP` and `E03_DOWN` are listed as separate Resources, but in the *physical* mine they share the same lane. The data deliberately splits them (each direction has its own edge with `capacity=1`), so they do not deadlock — but a "single-track ramp" interpretation would. | high | Honour the data: per-direction Resources. Document in `conceptual_model.md` as an explicit assumption: "single-direction capacity-1 lanes; no head-on contention modelled". |
| R2 | Routing under `ramp_closed` must reroute via bypass — the bypass adds ~700 m and a junction, plausibly increasing cycle time but not blocking ore flow entirely. We must verify by inspection that the bypass yields an *acyclic, complete* shortest-time path from PARK / pits to CRUSH and back. | high | In topology load, after applying scenario edge_overrides, run an `nx.has_path(g, src, dst)` check for every (truck_start, loader, CRUSH, park) pair; raise if disconnected. |
| R3 | "Sub-sample event_log for non-baseline" risks failing `test_event_log_csv_columns` if any sampling logic strips columns. | low | Never strip columns; sub-sample *rows* only. Default: log every event, all replications. Only fall back to sampling if file size becomes problematic (>100 MB) — unlikely at this scale. |
| R4 | Truncated normal sampling parameters: σ in CSV may be larger than μ for some configurations (e.g., `crusher_slowdown` σ=1.5 with μ=7.0 is fine; loader μ=4.5 σ=1.0 also fine). All fine, but clamp at `max(0.1, sample)`. | low | Implement `truncnorm` via `scipy.stats.truncnorm` or simple `max(0.1, np.random.normal)`. We pick the simple form to avoid scipy import friction. |
| R5 | Replication seeding: `base_random_seed + replication_index` may collide across scenarios that share base seed (all inherit baseline). | medium | Mix the scenario_id hash into the seed: `seed = base + 1000 * scenario_index + replication_index`. Document. |
| R6 | The intent says ≥30 replications. The prompt enforces ≥30. We commit to *exactly* 30 to fit the 45-min budget. | medium | Hardcode 30 in scenario YAMLs (already specified) — do not under-run. |

## Strengths

- Domain model table maps cleanly onto SimPy primitives (Resource per loader/crusher/capacity-1 edge; Process per truck).
- Risk surface (deadlock + log size + truncated normal bounds) is enumerated in 7.1–7.4.
- Done-definition is testable against `harness/evaluate_submission.py` directly.

## Decisions confirmed for refresh

- Edges with `capacity ≤ 1` → SimPy Resource(capacity=cap). Edges with `capacity ≥ 999` → no resource (free flow), only travel-time delay.
- Truck cycle: `PARK → loader → CRUSH → loader → CRUSH → ... → (sim_end)`. We do *not* return trucks to PARK at end of shift; trucks continue cycling until 480 min, last in-flight cycle is truncated at sim_end.
- Crusher dump records throughput. Truncated cycles where the truck dumps at t > 480 are *not* counted (they did not deliver in the shift). This biases low — acceptable, and consistent with "completed dump events" wording.
