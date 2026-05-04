---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-plan"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-plan-v0915-cold02
prev_fingerprint: sha256-decisions-v0915-cold02
created_at: 2026-05-04T00:00:11Z
universe: master
tournament_winner: universe-1
---

# Phase 06 — Master Plan (winner of multiverse tournament)

## File / folder layout

```text
submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02/
├── README.md                           # how to install / run / interpret
├── requirements.txt                    # pinned deps
├── run_experiment.py                   # entry point: runs all 6 scenarios
├── run_metadata.json                   # filled from template
├── token_usage.json                    # filled from template (zeros if not measured)
├── mine_sim/
│   ├── __init__.py
│   ├── topology.py                     # CSV → networkx DiGraph + edge metadata
│   ├── scenario.py                     # YAML loader + inheritance merge
│   ├── routing.py                      # shortest-path on open subgraph
│   ├── model.py                        # SimPy resources + truck process
│   ├── experiment.py                   # replication driver + seed control
│   ├── metrics.py                      # KPI aggregation + t-CI
│   └── io_outputs.py                   # results.csv / event_log.csv / summary.json writers
├── outputs/
│   ├── conceptual_model.md
│   ├── README.md                       # copy of root README
│   ├── results.csv
│   ├── summary.json
│   ├── event_log.csv
│   └── topology.png                    # optional
└── tests/
    ├── test_topology.py
    ├── test_scenario.py
    └── test_routing.py
```

## Module interfaces

```python
# mine_sim/topology.py
class Topology:
    graph: networkx.DiGraph
    nodes: dict[str, NodeMeta]      # id → NodeMeta
    edges: dict[str, EdgeMeta]      # id → EdgeMeta
    @classmethod
    def from_data_dir(cls, data_dir: Path) -> "Topology": ...
    def open_view(self, edge_overrides: dict) -> "Topology": ...

# mine_sim/scenario.py
class Scenario:
    scenario_id: str
    fleet_truck_count: int
    shift_minutes: float
    base_seed: int
    replications: int
    edge_overrides: dict
    node_overrides: dict
    dump_overrides: dict
    travel_noise_cv: float
    @classmethod
    def load(cls, scenario_path: Path, scenarios_dir: Path) -> "Scenario": ...

# mine_sim/routing.py
class Router:
    def __init__(self, topo: Topology): ...
    def shortest_path(self, src: str, dst: str) -> list[str]: ...   # node ids
    def edges_on(self, path: list[str]) -> list[str]: ...           # edge ids

# mine_sim/model.py
class MineModel:
    env: simpy.Environment
    def __init__(self, env, topo, scenario, router, rng, event_sink): ...
    def truck_process(self, truck_id: str): ...
    def run_replication(self) -> ReplicationResult: ...

# mine_sim/experiment.py
def run_scenario(scenario: Scenario, topo: Topology, replications: int)
                 -> list[ReplicationResult]: ...

# mine_sim/metrics.py
def aggregate(results: list[ReplicationResult]) -> ScenarioSummary: ...
def t_ci95(values: list[float]) -> tuple[float, float]: ...

# mine_sim/io_outputs.py
def write_results_csv(path, all_results): ...
def write_event_log_csv(path, events): ...
def write_summary_json(path, summaries, assumptions, limitations): ...
```

## Sequence diagram (truck cycle)

```mermaid
sequenceDiagram
    participant T as Truck
    participant Disp as Dispatcher
    participant E as Edge resource
    participant L as Loader
    participant C as Crusher

    T->>Disp: choose loader (nearest_available)
    Disp-->>T: target loader
    loop edges from PARK to LOAD
        T->>E: request capacity
        E-->>T: granted
        T->>T: travel time = dist / speed * noise
        T->>E: release
    end
    T->>L: request loader
    L-->>T: granted
    T->>T: load time ~ TruncNorm(mean, sd)
    T->>L: release  → emit dump_destination
    loop edges to CRUSH
        T->>E: request / travel / release
    end
    T->>C: request crusher
    C-->>T: granted
    T->>T: dump time ~ TruncNorm
    T->>C: release  → emit tonnes
    Note over T: cycle ends; loop until shift ends
```

## TODO DAG

| ID | Task | Depends | Done when |
|----|------|---------|-----------|
| T-001 | Scaffold submission folder + requirements.txt + manifest template fill | — | folder exists with `requirements.txt` |
| T-002 | Implement `mine_sim/topology.py` (CSV loader, networkx graph, edge capacity metadata) | T-001 | `python -c "from mine_sim.topology import Topology; Topology.from_data_dir(...)"` succeeds |
| T-003 | Implement `mine_sim/scenario.py` (YAML loader with `inherits: baseline` deep merge + overrides) | T-001 | All 6 scenarios load and overrides apply |
| T-004 | Implement `mine_sim/routing.py` (open subgraph, weighted shortest path by time) | T-002, T-003 | path LOAD_S→CRUSH under `ramp_closed` uses bypass |
| T-005 | Implement `mine_sim/model.py` (SimPy resources, truck process, dispatch logic) | T-002, T-003, T-004 | One replication runs and emits events |
| T-006 | Implement `mine_sim/experiment.py` (replication driver with seeded RNG streams) | T-005 | 30 reps for baseline run end-to-end |
| T-007 | Implement `mine_sim/metrics.py` (KPI aggregation + t-CI95 + bottleneck ranking) | T-005 | summary numbers populate |
| T-008 | Implement `mine_sim/io_outputs.py` (CSV/JSON writers with required columns/keys) | T-006, T-007 | Files match required schema |
| T-009 | Implement `run_experiment.py` (drives all 6 scenarios, writes outputs/) | T-006, T-007, T-008 | `python run_experiment.py` produces all 5 required files |
| T-010 | Write `outputs/conceptual_model.md` (system boundary, entities, resources, events, state, assumptions, KPIs) | T-005 | section coverage complete |
| T-011 | Write `outputs/README.md` + root `README.md` (install, run, interpret) | T-009 | answers all 6 decision questions |
| T-012 | Run end-to-end & verify with `evaluate_submission.py` | T-009, T-010, T-011 | 18 + 6 checks all pass |
| T-013 | Time the run with `measure_run.py` | T-012 | run_metrics.json produced |
| T-014 | (Optional) topology.png + animation | T-009 | nice-to-have |

## Risk gates

- After T-005, smoke-run baseline 1-rep before scaling to 30.
- After T-009, run `evaluate_submission.py` on whatever scenarios are present
  to catch schema bugs before all 30 reps × 6 scenarios complete.
