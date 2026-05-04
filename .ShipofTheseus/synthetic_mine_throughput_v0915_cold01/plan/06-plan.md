---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-plan
fingerprint: sha256:pl06-v0915-cold01
prev_fingerprint: sha256:dc05-v0915-cold01
created_at: 2026-05-04T11:18:30Z
---

# Phase 06 — Implementation plan

## Module decomposition

```
submissions/2026-05-04__001_..._shipoftheseus-v0915-cold01/
├── run_experiment.py            CLI entry point + per-scenario orchestration
├── mine_sim/
│   ├── __init__.py              public exports
│   ├── topology.py              graph construction, scenario overrides, edge_time_min
│   ├── scenario.py              YAML loader with `inherits:` deep-merge
│   ├── resources.py             SimPy resource pool + dump/loader configs
│   ├── entities.py              truck SimPy process generator + per-truck metrics
│   ├── experiment.py            single-replication driver + path precomputation
│   ├── analysis.py              CI95 student-t + bottleneck ranking + edge-utilisation
│   └── event_log.py             streaming event recorder + CSV writer
├── tests/
│   ├── __init__.py
│   ├── test_topology.py
│   ├── test_conservation.py
│   ├── test_repro.py
│   ├── test_analytical.py
│   └── test_schema.py
└── outputs/                     populated by run_experiment.py
```

## Inter-module sequence (Mermaid)

```mermaid
sequenceDiagram
  participant CLI as run_experiment
  participant SC as scenario.load_scenarios
  participant TP as topology.Topology
  participant EX as experiment.run_replication
  participant RES as resources.build_resource_pool
  participant TR as entities.truck_process
  participant ER as event_log.EventRecorder
  participant AN as analysis.aggregate_scenario

  CLI->>SC: load all scenario YAMLs
  CLI->>TP: build base graph from edges.csv
  loop per scenario
    CLI->>TP: graph_for_scenario(edge_overrides)
    CLI->>EX: run_replication(cfg, ..., seed)
    EX->>RES: build_resource_pool(env, cfg)
    EX->>ER: new EventRecorder
    loop per truck
      EX->>TR: env.process(truck_process)
    end
    EX->>EX: env.run(until=shift_end+30)
    EX-->>CLI: (row, event_rows)
  end
  CLI->>AN: aggregate_scenario(rows, cfg)
  CLI->>CLI: write results.csv, summary.json, event_log.csv
```

## Key interfaces / dataclasses

```python
@dataclass
class NodeAttr:
    node_id: str
    node_name: str
    node_type: str
    x_m: float
    y_m: float
    z_m: float
    capacity: Optional[float]
    service_time_mean_min: Optional[float]
    service_time_sd_min: Optional[float]

@dataclass
class EdgeAttr:
    edge_id: str
    from_node: str
    to_node: str
    distance_m: float
    max_speed_kph: float
    road_type: str
    capacity: int
    closed: bool

@dataclass
class LoaderConfig:
    loader_id: str
    node_id: str
    bucket_capacity_t: float
    mean_load_min: float
    sd_load_min: float

@dataclass
class DumpConfig:
    dump_id: str
    node_id: str
    mean_dump_min: float
    sd_dump_min: float

@dataclass
class TruckMetrics:
    truck_id: str
    cycles_completed: int
    tonnes_delivered: float
    cycle_times_min: list[float]
    busy_time_min: float
    loader_queue_time_min: float
    crusher_queue_time_min: float

class ResourcePool:  # see plan/candidates/universe-1/06-plan.md for detail
    env, loaders, loader_cfg, edges, edge_capacity, crusher, crusher_cfg, ...
```

## TODO DAG

| ID | Title | Depends on | Done when |
| --- | --- | --- | --- |
| T-001 | Copy `data/` into submission folder so it is self-contained | — | csv files match repo `benchmarks/.../data/` byte-for-byte |
| T-002 | `mine_sim/topology.py` (build, override, shortest path, edge_time_min) | T-001 | `python -c "from mine_sim.topology import Topology"` succeeds |
| T-003 | `mine_sim/scenario.py` (YAML inherit deep-merge) | T-001 | trucks_4 resolves to inheritance of baseline + truck_count override |
| T-004 | `mine_sim/resources.py` (loader/edge/crusher SimPy resources) | T-002 | crusher_slowdown override flows through |
| T-005 | `mine_sim/event_log.py` (recorder + CSV writer) | — | columns match required + extra columns |
| T-006 | `mine_sim/entities.py` (truck_process, pick_loader, truncated_normal) | T-002, T-004, T-005 | runs through one cycle in pytest |
| T-007 | `mine_sim/experiment.py` (run_replication) | T-006 | returns (row, event_rows) for one rep |
| T-008 | `mine_sim/analysis.py` (CI95 + bottleneck ranking incl. edges) | T-007 | summary block has top_bottlenecks ≥ 3 |
| T-009 | `run_experiment.py` (CLI orchestrator) | T-002–T-008 | produces results.csv, summary.json, event_log.csv |
| T-010 | `tests/test_topology.py` | T-002 | reachability, ramp_closed reroute |
| T-011 | `tests/test_conservation.py` | T-007 | tonnes only on dump_end, utilisation ∈ [0,1] |
| T-012 | `tests/test_repro.py` | T-007 | same seed → identical totals |
| T-013 | `tests/test_analytical.py` | T-007 | baseline t/h ≤ 1714 AND ≥ 1450 |
| T-014 | `tests/test_schema.py` | T-008, T-009 | summary.json validates `expected/summary_schema.json` |
| T-015 | `outputs/conceptual_model.md` (with §13 grading map) | T-009 | covers all required sections |
| T-016 | `outputs/README.md` | T-009 | answers all six operational questions |
| T-017 | `submission.yaml` + `TRACE_POINTER.md` | T-009 | reflects v0915 metadata |
| T-018 | Run `harness/measure_run.py` | T-009 | run_metrics.json populated |
| T-019 | Run `harness/evaluate_submission.py` | T-018 | evaluation_report.json passed=total |

Critical path: T-001 → T-002 → T-004 → T-006 → T-007 → T-009 → T-018 → T-019.

## Module assignments

| TODO | Files touched |
| --- | --- |
| T-002 | `mine_sim/topology.py` (≈ 130 LoC) |
| T-003 | `mine_sim/scenario.py` (≈ 50 LoC) |
| T-004 | `mine_sim/resources.py` (≈ 110 LoC) |
| T-005 | `mine_sim/event_log.py` (≈ 50 LoC) |
| T-006 | `mine_sim/entities.py` (≈ 220 LoC) |
| T-007 | `mine_sim/experiment.py` (≈ 110 LoC) |
| T-008 | `mine_sim/analysis.py` (≈ 100 LoC; bigger than v0914 due to edge-utilisation in bottlenecks) |
| T-009 | `run_experiment.py` (≈ 150 LoC) |
| T-010..T-014 | `tests/*.py` (≈ 50 LoC each) |
| T-015..T-016 | `outputs/conceptual_model.md`, `outputs/README.md` |

## Open questions deferred to phase 11 sprint

- Should ramp/ crusher-approach edges show in `top_bottlenecks` always, or only when their utilisation > 0.5? Current decision: always include, but report utilisation_mean = 0.0 if never traversed.
- Should v0915 add a 7th proposed scenario? Decision: yes — `crusher_upgrade` (mean 2.5 min) — to demonstrate the binding constraint shifts away from crusher when the service rate is increased.
