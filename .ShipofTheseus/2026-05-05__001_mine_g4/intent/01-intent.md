---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 01-intent
fingerprint: intent-2026-05-05-001-mine-g4
prev_fingerprint: naming-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
mindmap_quality_grade: A
mindmap_node_count: 28
---

# 01 — Intent + Mindmap

## Goal

Produce a SimPy discrete-event simulation of a synthetic 8-hour mine haulage shift that:

1. Reads the topology, fleet, loader, dump, and scenario data under `benchmarks/001_synthetic_mine_throughput/data/`.
2. Runs 6 required scenarios — `baseline`, `trucks_4`, `trucks_12`, `ramp_upgrade`, `crusher_slowdown`, `ramp_closed`.
3. Performs ≥ 30 replications per scenario with deterministic seed control and stochastic loading / dumping / travel.
4. Emits machine-readable artifacts under the submission's `outputs/`:
   - `conceptual_model.md`
   - `README.md`
   - `results.csv`
   - `summary.json`
   - `event_log.csv`
5. Answers the 6 operational decision questions (throughput, bottlenecks, fleet sizing, ramp upgrade, crusher sensitivity, ramp closure impact).

## Mindmap

```mermaid
mindmap
  root((Mine throughput simulation))
    Inputs
      nodes.csv (15 nodes)
      edges.csv (34 directed edges)
      trucks.csv (12 trucks; baseline uses 8)
      loaders.csv (LOAD_N slow/close, LOAD_S fast/far)
      dump_points.csv (CRUSH primary, WASTE optional)
      scenarios YAML (baseline + 5 variants)
    Topology
      Directed graph
      Capacity-1 edges (ramp E03, pit roads E07/E09, crusher approach E05)
      Bypass route via J7-J8
      Dijkstra shortest-time routing
    Entities
      Truck processes
      Tonnes payload per cycle
    Resources
      Loaders L_N, L_S (Resource capacity 1)
      Crusher D_CRUSH (Resource capacity 1)
      Capacity-1 road segments (per-edge Resource)
    Events
      shift_start, dispatch, load_start, load_end
      depart_loaded, arrive_crusher, dump_start, dump_end
      depart_empty, arrive_loader, shift_end
    Stochasticity
      Truncated normal load and dump times
      Travel CV 0.10 multiplicative noise
    Outputs
      results.csv (per replication)
      summary.json (aggregated CIs)
      event_log.csv (per-event trace)
    Validation
      trucks_12 > trucks_4
      ramp_upgrade >= 0.95 baseline
      crusher_slowdown < baseline
      ramp_closed <= 1.05 baseline
      saturation 4-to-8 vs 8-to-12
```
