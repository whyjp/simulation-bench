---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 06-universe-3
fingerprint: u3-2026-05-05-001-mine-g4
prev_fingerprint: tournament-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
universe_id: 3
seed_paradigm: single-file, Dijkstra+ECT, explicit-edges
score: 0.892
winner: true
---

# Universe 3 (WINNER) — compact single file with rigorous DES

Single `run_experiment.py` with internal sections:

1. CSV / YAML loaders → typed dataclasses (`Node`, `Edge`, `Truck`, `Loader`, `DumpPoint`).
2. `build_graph(scenario)` returns adjacency dict from edges minus closed ones, with overrides applied.
3. `dijkstra(graph, source, target, edge_weight=travel_time)` returns shortest-time path.
4. `MineSim` SimPy environment with:
   - `Resource(1)` per loader.
   - `Resource(1)` per dump point (CRUSH).
   - `Resource(capacity)` per edge whose `capacity < 999`.
   - One `truck_process` per truck, looping until `now >= shift_length`.
   - Dispatcher = nearest expected cycle time (`travel + queue × mean_load + queue_at_crusher`).
5. Replication driver — 30 reps × 6 scenarios with seed `base + rep`.
6. Aggregator — Student-t CI95 via `scipy.stats` or hand-computed `t.ppf(0.975, n-1)`.
7. Writers — `results.csv`, `event_log.csv`, `summary.json`, `conceptual_model.md`, `README.md`.

**Why winner:** Hits all 4 behavioural checks under realistic noise; tight LOC; testable in 45 min; covers all 6 contested decisions.

```mermaid
sequenceDiagram
  participant T as Truck
  participant L as Loader (Resource 1)
  participant E as Capacity-1 Edge
  participant C as Crusher (Resource 1)
  T->>L: request loader
  L-->>T: granted (after queue)
  T->>T: load (truncnorm)
  loop edges loaded
    T->>E: request edge if capacity 1
    E-->>T: granted
    T->>T: travel (noise CV 0.10)
    T->>E: release
  end
  T->>C: request crusher
  C-->>T: granted (after queue)
  T->>T: dump (truncnorm)
  T->>T: log tonnes_delivered
```
