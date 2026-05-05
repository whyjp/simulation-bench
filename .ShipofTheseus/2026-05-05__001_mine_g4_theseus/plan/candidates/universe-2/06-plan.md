---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: plan
universe: 2
grade: G4
fingerprint: "P06-uni2-plan-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-uni2-meta-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:09:30Z"
modules: 9
todo_count: 12
---

# Universe-2 plan — resource-first, dynamic routing

## Module layout

```
submissions/<folder>/
├── run_experiment.py
├── mine_sim/
│   ├── __init__.py
│   ├── data_io.py
│   ├── graph.py                 # exposes Dijkstra each call
│   ├── world.py                 # ResourceWorld: timed resources, queue_len views
│   ├── dispatcher.py            # picks loader for each truck
│   ├── truck.py                 # passive consumer
│   ├── simulation.py
│   ├── outputs.py
│   └── invariants.py
├── tests/test_invariants.py
└── outputs/
```

## Differences vs universe-1 (≥20 lines diff, semantic)

a- New module `world.py` (resource registry promoted to a class with timed-resource views) replaces the flat dict in `registry.py`.
b- New module `dispatcher.py` (separate dispatching logic) replaces the inline `pick_loader` in `truck.py`.
c- `graph.shortest_time_path` is called *each cycle* (not precomputed) — slower but handles dynamic edge state.
d- `truck_proc` is shorter (<20 LOC) because it delegates loader pick + path to `dispatcher`.
e- Resource statistics are first-class (`TimedResource` wraps `simpy.Resource` and tracks `cumulative_busy_time`).

## TODO DAG

| ID | Title |
| -- | ----- |
| T-001..T-004 | same as universe-1 (data_io + graph) |
| T-005 | world.ResourceWorld + TimedResource |
| T-006 | dispatcher.Dispatcher.assign |
| T-007 | truck.truck_proc (passive) |
| T-008 | simulation.run_replication |
| T-009 | invariants.assert_all |
| T-010 | outputs.write_all |
| T-011 | run_experiment.main |
| T-012 | tests |

## Cost analysis

Dynamic Dijkstra in 30 reps × 6 scenarios × ~20 cycles × 12 trucks = ~43,200 calls × ~5ms = ~3.6 min. Within budget but eats into total wall.

## Risk

Dynamic routing introduces non-determinism *if* two paths tie — must add tie-break. Adds debugging time we don't have at 45-min budget.
