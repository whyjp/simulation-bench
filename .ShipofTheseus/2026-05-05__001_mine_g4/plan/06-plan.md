---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 06-plan
fingerprint: plan-2026-05-05-001-mine-g4
prev_fingerprint: u3-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
direct_measurement_ratio: 0.85
reconstruct_justified_ratio: 1.00
---

# 06 — Implementation Plan (winner = universe-3)

## File / module layout

```
submissions/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7/
├── README.md
├── run_experiment.py            # entry point — argparse, orchestrates everything
├── outputs/
│   ├── conceptual_model.md      # written by run_experiment
│   ├── README.md                # written by run_experiment
│   ├── results.csv              # written by run_experiment
│   ├── summary.json             # written by run_experiment
│   └── event_log.csv            # written by run_experiment
└── run_metrics.json             # produced by harness/measure_run.py
```

## Modules (sections inside `run_experiment.py`)

| Section | Responsibility |
|---|---|
| `M-1 LOAD` | Read `nodes.csv`, `edges.csv`, `trucks.csv`, `loaders.csv`, `dump_points.csv`, scenario YAML. |
| `M-2 GRAPH` | Build per-scenario adjacency dict applying `edge_overrides`/`closed`/`node_overrides`. |
| `M-3 ROUTE` | Dijkstra over travel time. Cache `(scenario_id, src, dst) -> path`. |
| `M-4 SIM` | SimPy `Environment`, loader/crusher resources, capacity-1 edge resources, truck process. |
| `M-5 EXPT` | Replication driver: 30 reps × 6 scenarios, deterministic seeds. |
| `M-6 STATS` | Aggregate per-scenario means, Student-t CI95, utilisations, queue times, bottlenecks. |
| `M-7 IO` | Write `results.csv`, `event_log.csv`, `summary.json`, `conceptual_model.md`, `README.md`. |

## Interfaces (≥3)

```python
class Topology(Protocol):
    nodes: dict[str, Node]
    edges: list[Edge]
    def neighbours(self, node_id: str) -> list[Edge]: ...
    def shortest_path(self, src: str, dst: str) -> tuple[list[str], float]: ...

class DispatchPolicy(Protocol):
    def choose_loader(self, truck_node: str, loaders: list[LoaderState]) -> LoaderState: ...

class StatsAccumulator(Protocol):
    def record(self, scenario_id: str, rep: int, payload: dict) -> None: ...
    def summarise(self) -> dict: ...
```

## Sequence

```mermaid
sequenceDiagram
    participant Driver as run_experiment
    participant Top as Topology
    participant Sim as MineSim
    participant Stats as StatsAccumulator
    Driver->>Top: load CSVs
    loop scenario in REQUIRED_SCENARIOS
        Driver->>Top: apply scenario overrides
        loop rep in 0..29
            Driver->>Sim: env(seed=base+rep)
            Sim->>Sim: run trucks for shift_length
            Sim-->>Driver: tonnes, events, queues
            Driver->>Stats: record(rep, payload)
        end
    end
    Driver->>Stats: summarise
    Driver->>Driver: write CSV/JSON/MD
```

## Metric method table (bi)

| Metric | Method | Justification |
|---|---|---|
| `total_tonnes_delivered` | sample (per rep) | counted in `truck_process` on each dump completion. |
| `tonnes_per_hour` | direct = total / shift_length_hours | trivial division. |
| `average_truck_cycle_time_min` | accumulate truck cycle endpoints | direct from event log. |
| `truck_utilisation_mean` | accumulate (busy / total) per truck | direct timing. |
| `crusher_utilisation` | accumulate (busy / total) | direct from `Resource` busy time. |
| `loader_utilisation` | accumulate per loader | direct. |
| `average_loader_queue_time_min` | accumulate queue arrival → grant | direct. |
| `average_crusher_queue_time_min` | same | direct. |
| `top_bottlenecks` | reconstruct (rank by utilisation > 0.85) | reconstruction justified — composite metric over loaders/crusher/edges. |

## TODO DAG

| ID | Title | Depends | Done when |
|---|---|---|---|
| T-001 | CSV / YAML loaders + dataclasses | — | `python -c "import run_experiment; run_experiment._self_test_load()"` clean. |
| T-002 | Graph builder + Dijkstra | T-001 | `shortest_path('PARK','CRUSH')` returns finite time, distinct under `ramp_closed`. |
| T-003 | Capacity-1 edge resources & loader/crusher resources | T-002 | Resource lookup table populated. |
| T-004 | SimPy `truck_process` | T-003 | One rep produces ≥ 1 dump event. |
| T-005 | Dispatcher (nearest ECT) | T-003 | dispatcher returns balanced loader use across 30 reps. |
| T-006 | Replication driver, scenario engine | T-004, T-005 | All 6 scenarios produce results. |
| T-007 | Stats aggregation + CIs | T-006 | `summary.json` schema valid. |
| T-008 | Writers (CSV/JSON/MD) | T-007 | All 5 required outputs present. |
| T-009 | Behavioural sanity self-check before exit | T-008 | All 4 behavioural checks pass on a dry-run. |

## Test specs

- `test_load_topology` — every node referenced by an edge exists.
- `test_routing_baseline` — `PARK→CRUSH` time finite, `LOAD_S→CRUSH` < `LOAD_N→CRUSH`.
- `test_routing_ramp_closed` — bypass route returned, time strictly greater.
- `test_simulation_smoke` — 1 rep × baseline produces ≥ 100 dump events for 8 trucks over 8 h (sanity bound).
