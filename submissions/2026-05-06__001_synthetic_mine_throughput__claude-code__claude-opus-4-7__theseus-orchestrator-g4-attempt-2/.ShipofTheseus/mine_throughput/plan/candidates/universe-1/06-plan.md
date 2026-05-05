---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan (universe-1)"
fingerprint: "u1-plan-g4-attempt2-v1"
prev_fingerprint: "u1-meta-g4-attempt2-v1"
created_at: "2026-05-06T00:10:30Z"
grade: G4
universe: 1
---

# Universe 1 — Plan (canonical)

## 1. Files (≥ 5)

| Path | Responsibility |
| --- | --- |
| `code/mine/__init__.py` | empty marker |
| `code/mine/topology.py` | load CSVs → networkx DiGraph; edge attributes (distance_m, max_speed_kph, capacity, closed); shortest-path helpers |
| `code/mine/scenarios.py` | YAML loader with `inherits` deep merge; apply `edge_overrides`, `node_overrides`, `dump_point_overrides` |
| `code/mine/routing.py` | per-scenario shortest-time path matrix; precomputed once per scenario |
| `code/mine/sim.py` | SimPy model — `MineSim`, `truck_process`, event_log emission, resource bookkeeping |
| `code/mine/experiment.py` | Replication driver, summary aggregation, CI95 helper, summary.json builder |
| `run_experiment.py` | entry point at submission root; `sys.path.insert(0, "code"); from mine.experiment import run_all; run_all(...)` |
| `requirements.txt` | simpy, numpy, pandas, networkx, pyyaml |
| `outputs/conceptual_model.md` | model description (boundary, entities, resources, events, state, assumptions, measures) |
| `outputs/README.md` | install + run + decision-question answers |

## 2. Diagrams + interfaces (≥ 1 sequence + ≥ 1 graph + ≥ 3 interfaces)

### sequenceDiagram — truck cycle

```mermaid
sequenceDiagram
    participant T as Truck
    participant R as Routing
    participant E as Edge(cap=1)
    participant L as Loader
    participant C as Crusher
    T->>R: get path PARK -> loader
    loop traverse edges
      T->>E: request (if cap=1)
      E-->>T: granted
      T->>T: yield timeout(travel_min)
      T->>E: release
    end
    T->>L: request
    L-->>T: granted
    T->>T: yield timeout(load_min)
    T->>L: release; loaded=True
    loop traverse edges to crusher
      T->>E: request / yield / release
    end
    T->>C: request
    C-->>T: granted
    T->>T: yield timeout(dump_min)
    T->>C: release; loaded=False
```

### graph — module dependency

```mermaid
graph LR
  experiment --> sim
  experiment --> scenarios
  sim --> routing
  sim --> topology
  routing --> topology
  scenarios --> topology
```

### Interfaces (≥ 3)

```python
# mine/topology.py
def load_topology(data_dir: Path) -> Topology: ...
@dataclass
class Topology:
    graph: nx.DiGraph
    nodes: dict[str, NodeMeta]
    edges: dict[str, EdgeMeta]
    loaders: dict[str, LoaderMeta]
    dump_points: dict[str, DumpMeta]
    trucks: list[TruckMeta]

# mine/scenarios.py
def load_scenario(path: Path, all_scenarios: dict[str, dict]) -> ScenarioConfig: ...
def apply_overrides(topology: Topology, scenario: ScenarioConfig) -> Topology: ...

# mine/routing.py
def shortest_time_path(graph: nx.DiGraph, src: str, dst: str) -> tuple[list[str], float]: ...

# mine/sim.py
def simulate(topology: Topology, scenario: ScenarioConfig, *, seed: int, replication: int)
    -> SimResult: ...
@dataclass
class SimResult:
    events: list[Event]
    total_tonnes_delivered: float
    cycle_times_min: list[float]
    truck_utilisation: dict[str, float]
    crusher_utilisation: float
    loader_utilisation: dict[str, float]
    loader_queue_waits: dict[str, list[float]]
    crusher_queue_waits: list[float]
    edge_busy_time: dict[str, float]

# mine/experiment.py
def run_all(benchmark_dir: Path, output_dir: Path) -> None: ...
def aggregate(results: list[SimResult]) -> ScenarioSummary: ...
def ci95_two_sided(values: Sequence[float]) -> tuple[float, float]: ...
```

## 3. TODO DAG

| ID | Task | Depends | Done when |
| --- | --- | --- | --- |
| T-001 | scaffold `code/mine/{__init__,topology,scenarios,routing,sim,experiment}.py` | — | imports succeed |
| T-002 | `topology.load_topology` reads 5 CSVs and builds DiGraph | T-001 | unit smoke: 15 nodes, 34 edges, capacity-1 set = {E03_UP, E03_DOWN, E05_TO_CRUSH, E05_FROM_CRUSH, E07_TO_LOAD_N, E07_FROM_LOAD_N, E09_TO_LOAD_S, E09_FROM_LOAD_S} |
| T-003 | `scenarios.load_scenario` deep-merge inheritance + overrides | T-002 | unit smoke: trucks_4 → fleet.truck_count==4, baseline keys preserved |
| T-004 | `routing.shortest_time_path` Dijkstra on weight = `distance_m / (max_speed_kph * 1000/60)` | T-002 | unit smoke: PARK→CRUSH path exists for baseline |
| T-005 | `sim.simulate` SimPy world: trucks, loader resources, crusher resource, capacity-1 edge resources, event log | T-002, T-003, T-004 | 1 rep baseline, 8 trucks, returns SimResult with throughput > 0 |
| T-006 | `experiment.run_all` loops 6 scenarios × 30 reps, writes results.csv, summary.json, event_log.csv | T-005 | all 4 output files exist with required columns/keys |
| T-007 | top-level `run_experiment.py` and `requirements.txt` | T-006 | `python run_experiment.py` returns 0 |
| T-008 | conceptual_model.md + README.md (in outputs/) | T-006 | files cover boundary/entities/resources/events/state/assumptions/measures + Q1–Q6 answers |
| T-009 | top-level convenience copies of conceptual_model.md and README.md | T-008 | files exist |
| T-010 | quality gates: pytest public_tests + harness/evaluate_submission.py | T-007, T-008 | pytest 0 fails; pass_rate ≥ 95% |

## 4. Per-module sequenceDiagrams

```mermaid
sequenceDiagram
  participant exp as experiment.run_all
  participant scn as scenarios
  participant top as topology
  participant rt as routing
  participant sm as sim
  exp->>top: load_topology(data_dir)
  exp->>scn: load all scenarios
  loop for each scenario
    exp->>scn: apply_overrides(topology, scenario)
    exp->>rt: precompute shortest paths
    loop for replication 0..29
      exp->>sm: simulate(topology', scenario, seed, rep)
      sm-->>exp: SimResult
    end
    exp->>exp: aggregate -> ScenarioSummary
  end
  exp->>exp: write results.csv / summary.json / event_log.csv
```

```mermaid
sequenceDiagram
  participant tp as truck_process(env, ...)
  participant rl as edge_resources[edge_id]
  participant lr as loader_resources[loader_id]
  participant cr as crusher_resource
  loop for each leg in route
    tp->>rl: request (if cap=1)
    tp->>tp: yield timeout(travel_min(edge, loaded, rng))
    tp->>rl: release
  end
  tp->>lr: request
  tp->>tp: yield timeout(load_min(loader, rng))
  tp->>lr: release; loaded=True
  loop for each leg to crusher
    tp->>rl: request/release
  end
  tp->>cr: request
  tp->>tp: yield timeout(dump_min(rng))
  tp->>cr: release; loaded=False
```

## 5. Data structure invariants

| Invariant | Topology | Access | Bounds |
| --- | --- | --- | --- |
| `Topology.graph` is a directed graph with edges keyed `(from_node, to_node)`; `edge_id` stored as edge attribute | DiGraph | `graph[u][v]` | 34 edges, 15 nodes |
| Capacity-1 edges form a set `cap1_edges ⊂ edge_ids` | derived | `topology.cap1_edges` | size = 8 in baseline |
| Scenario inheritance forms a tree rooted at `baseline` | dict-of-dicts | `scenarios['trucks_4']` resolves via `inherits` | depth ≤ 2 |
| `ScenarioConfig` is a frozen dataclass | dataclass | direct attr | — |
| `Event` is a flat dataclass with all REQUIRED columns plus optional fields | list[Event] | `result.events` | < 10 000 per rep |
| `MineSim.edge_resources` keyed by `edge_id` | dict[str, simpy.Resource] | direct | only for edges with capacity ≤ 1 |
| `MineSim.loader_resources` keyed by `loader_id` | dict[str, simpy.Resource] | direct | size = #loaders |

## 6. Test surface mapping

| Invariant | Test |
| --- | --- |
| Required output files | `public_tests/test_required_outputs.py::test_required_output_files_exist` |
| summary.json schema | `public_tests/test_summary_schema.py::test_summary_*` |
| results.csv columns | `public_tests/test_csv_outputs.py::test_results_csv_columns` |
| event_log.csv columns | `public_tests/test_csv_outputs.py::test_event_log_csv_columns` |
| Behavioural sanity | `harness/evaluate_submission.py::behavioural_checks` |
| Smoke: 1 rep baseline | inline `if __name__ == "__main__":` block in `mine/experiment.py` (not a unit test, executed in T-005 done check) |

## 7. Error handling / fallback policy

| Module | Error | Policy |
| --- | --- | --- |
| topology | missing CSV file | raise FileNotFoundError loud |
| topology | duplicate node_id | raise ValueError loud |
| scenarios | unknown `inherits` parent | raise ValueError loud |
| routing | no path exists | raise NetworkXNoPath; sim catches and emits `route_blocked` event; truck idles for the rest of shift |
| sim | sample produces ≤0 service time | clamped to 0.1 min via truncation helper |
| experiment | replication crashes | log to stderr; continue with remaining reps; record `crashed=True` in run_metrics (defensive — not expected) |

## 8. Implementation guidance per TODO

- T-002 topology: parse CSVs with `pandas.read_csv`. Coerce numeric columns. Build `nx.DiGraph` and add edges with attrs `{distance_m, max_speed_kph, capacity, closed, edge_id, road_type}`. Provide `edge_travel_min(edge, loaded, rng, cv=0.10) = base_min * (1 + cv * rng.standard_normal())` clamped to `≥ 0.1 * base_min`.
- T-003 scenarios: dict-merge with overrides for `edge_overrides`, `node_overrides`, `dump_point_overrides`, `fleet`, `simulation`, `routing`, `dispatching`, `stochasticity`. Apply by mutating a copy of `Topology`.
- T-004 routing: weight = `distance_m / (max_speed_kph * 1000 / 60)` (kph → m/min: `× 1000/60`). Use `nx.dijkstra_path`. Precompute once per scenario (after closures applied).
- T-005 sim: `MineSim` constructor takes Topology + ScenarioConfig + rng + replication. Build resources for `cap1_edges`, `loaders`, `crusher`. Spawn `n=fleet.truck_count` truck processes. Each truck has `state ∈ {empty, loaded}` and runs `cycle()` forever:
  1. Choose loader via `nearest_available_loader` policy (prefer idle loader; tie-break shortest expected time).
  2. Travel PARK→loader (or current_node→loader), holding cap-1 edge Resources during traversal.
  3. Loading: request loader Resource, yield truncnorm(load_μ, σ), release; loaded=True; payload=bucket_capacity_tonnes.
  4. Travel loader→CRUSH.
  5. Dumping: request crusher, yield truncnorm(dump_μ, σ), release; loaded=False; on dump_end emit event with payload_tonnes; if env.now < 480 increment total tonnes else discard.
  6. Repeat (continue to step 1 with current_node = CRUSH).
- T-006 experiment: builds `seed = base + 10000 * scenario_idx + replication_idx`. Calls simulate, collects events, accumulates per-scenario lists, computes mean / CI95 / utilisation. Writes outputs.
- T-007 entrypoint: `python run_experiment.py` from submission root finds `benchmarks/001_synthetic_mine_throughput/data/` by walking up from `__file__` to repo root, OR accepts `--data-dir` and `--output-dir` CLI args. Default both to repo-relative paths.
- T-008 docs: write conceptual_model.md (use the framework from prompt — boundary / entities / resources / events / state / assumptions / measures) and README.md (install / run / Q1–Q6 answers).
