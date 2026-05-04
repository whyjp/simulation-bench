---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-1-plan
fingerprint: sha256:u1p-v0915-cold01
prev_fingerprint: sha256:u1m-v0915-cold01
created_at: 2026-05-04T11:18:55Z
---

# Universe 1 — Plan (domain-first)

## Module shape

| Module | Responsibility | Key types | LoC |
| --- | --- | --- | --- |
| `mine_sim/topology.py` | Build directed graph, apply scenario overrides, shortest-time Dijkstra, `edge_time_min` | `NodeAttr`, `EdgeAttr`, `Topology` | ≈ 130 |
| `mine_sim/scenario.py` | Load YAML scenarios with deep-merge `inherits:` | — | ≈ 50 |
| `mine_sim/resources.py` | Build SimPy resource pool (loaders, crusher, capacity-bounded edges) | `LoaderConfig`, `DumpConfig`, `ResourcePool` | ≈ 110 |
| `mine_sim/entities.py` | `truck_process` SimPy generator + dispatcher + `truncated_normal` | `TruckMetrics`, helpers | ≈ 220 |
| `mine_sim/event_log.py` | Streaming event recorder | `EventRecorder` | ≈ 50 |
| `mine_sim/experiment.py` | Single-replication driver, path precomputation | — | ≈ 110 |
| `mine_sim/analysis.py` | CI95 + bottleneck ranking (incl. capacity-bounded edges) | — | ≈ 100 |
| `run_experiment.py` | CLI entry point | — | ≈ 150 |
| `tests/*.py` | Five test files | — | ≈ 50 ea |

## Critical path of build

```
topology.py → resources.py → event_log.py → entities.py → experiment.py → run_experiment.py
                                                              ↘
                                                              analysis.py
```

`scenario.py` is independent and can build in parallel.

## Bottleneck output (v0915 differentiator)

Universe 1 widens `top_bottlenecks` to include capacity-bounded edges:

```python
candidates = [
    {"resource": "crusher", "kind": "dump",   "utilisation_mean": ...},
    {"resource": "loader_L_N", "kind": "loader", "utilisation_mean": ...},
    {"resource": "loader_L_S", "kind": "loader", "utilisation_mean": ...},
    {"resource": "edge_E03_UP", "kind": "edge", "utilisation_mean": ...},
    {"resource": "edge_E03_DOWN", "kind": "edge", "utilisation_mean": ...},
    {"resource": "edge_E05_TO_CRUSH", "kind": "edge", "utilisation_mean": ...},
    {"resource": "edge_E05_FROM_CRUSH", "kind": "edge", "utilisation_mean": ...},
    {"resource": "edge_E07_TO_LOAD_N", "kind": "edge", "utilisation_mean": ...},
    {"resource": "edge_E09_TO_LOAD_S", "kind": "edge", "utilisation_mean": ...},
]
candidates.sort(key=lambda b: (b["utilisation_mean"], b["queue_min_mean"]), reverse=True)
top = candidates[:5]
```

## Multi-stream RNG (absorbed from Universe 3)

```python
master = np.random.default_rng(seed)
rng_load, rng_dump, rng_travel = master.spawn(3)
```

Each stream is consumed only by its concern, so changing one (e.g. travel CV) does not perturb the others. CRN-friendly.
