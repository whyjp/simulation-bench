---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: plan
universe: 1
grade: G4
fingerprint: "P06-uni1-plan-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-uni1-meta-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:08:00Z"
modules: 8
todo_count: 11
mermaid_diagrams: 1
---

# Universe-1 plan — domain-first, sequential, per-scenario precomputed paths

## Module layout

```
submissions/<folder>/
├── run_experiment.py            # CLI entry; loads data; iterates scenarios × reps
├── mine_sim/
│   ├── __init__.py
│   ├── data_io.py               # CSV + YAML loaders, scenario merging
│   ├── graph.py                 # build_graph, shortest_time_path (networkx)
│   ├── registry.py              # ResourceRegistry: loaders, crusher, cap-1 edges
│   ├── truck.py                 # truck_proc (SimPy generator)
│   ├── simulation.py            # run_replication: build env, schedule trucks
│   ├── outputs.py               # write results.csv, summary.json, event_log.csv
│   └── invariants.py            # I1-I5 runtime asserts
├── tests/test_invariants.py
└── outputs/                     # generated
```

## Module interfaces (≥3)

```python
# graph.py
def build_graph(nodes_csv: Path, edges_csv: Path, edge_overrides: dict) -> networkx.DiGraph: ...
def shortest_time_path(g: nx.DiGraph, src: str, dst: str, loaded: bool) -> list[str]: ...

# registry.py
@dataclass
class ResourceRegistry:
    loaders: dict[str, simpy.Resource]
    crusher: simpy.Resource
    edge_capacity: dict[str, simpy.Resource]   # only for capacity == 1 edges

# truck.py
def truck_proc(env, truck_id, scenario, registry, recorder): ...

# simulation.py
def run_replication(scenario: Scenario, seed: int) -> Replication: ...
```

## Module dependency

```mermaid
flowchart LR
  data_io --> simulation
  graph --> simulation
  registry --> simulation
  truck --> simulation
  simulation --> outputs
  simulation --> invariants
  run_experiment --> simulation
  run_experiment --> outputs
```

## TODO DAG

| ID | Title | Depends on | Done-when |
| -- | ----- | ---------- | --------- |
| T-001 | data_io.load_inputs | — | nodes/edges/trucks/loaders/dumps loaded as dicts |
| T-002 | data_io.load_scenarios | T-001 | inheritance merging works for all 6 YAMLs |
| T-003 | graph.build_graph | T-001, T-002 | networkx DiGraph reflects edge overrides + closures |
| T-004 | graph.shortest_time_path | T-003 | shortest path PARK→LOAD_N, PARK→LOAD_S, LOAD_*→CRUSH, CRUSH→LOAD_* |
| T-005 | registry.ResourceRegistry | T-003 | SimPy Resource(capacity=1) for each edge with capacity=1 |
| T-006 | truck.truck_proc | T-004, T-005 | one cycle reaches dump and records 100 t |
| T-007 | simulation.run_replication | T-006 | one rep returns rep dict with tonnes + cycle_times |
| T-008 | invariants.assert_all | T-007 | I1-I5 callable from inside run_replication |
| T-009 | outputs.write_all | T-007 | results.csv + summary.json + event_log.csv produced |
| T-010 | run_experiment.main | T-007, T-009 | CLI: `python run_experiment.py` runs all 6 × 30 |
| T-011 | tests | T-006, T-008 | unittest passes |

## §l Measurement contract (HARD-RULE 9.l)

| Metric | Method | Justification |
| ------ | ------ | ------------- |
| total_tonnes_delivered | direct (sum of dump-event payloads) | ground truth |
| tonnes_per_hour | direct (total / shift_length_hours) | ground truth |
| average_truck_cycle_time_min | direct (mean of cycle_end-cycle_start across cycles) | ground truth |
| crusher_utilisation | direct (busy_time / shift_min from SimPy resource statistics) | ground truth |
| loader_utilisation | direct | ground truth |
| average_loader_queue_time_min | direct (mean of (acquire_time - request_time)) | ground truth |
| top_bottlenecks | reconstruct (rank resources by utilisation, threshold 0.85) | reasoned: a resource above 85% utilisation in baseline is "bound" |

direct_measurement_ratio = 6/7 ≈ 0.86 (≥ 0.7 gate-6 PASS)
reconstruct_justified_ratio = 1/1 = 1.00

## §w Data structure invariants (HARD-RULE 9.w)

| Structure | Invariants | Topology | Access | Bounds |
| --------- | ---------- | -------- | ------ | ------ |
| `ResourceRegistry.edge_capacity` | every cap-1 edge in edges.csv has a SimPy Resource | dict[edge_id → Resource] | O(1) request/release | ≤ 8 entries (the cap-1 edges) |
| `Scenario.precomputed_paths` | every (origin, dest) pair has a non-empty list of edge_ids | dict[(str,str) → list[str]] | O(1) lookup | ≤ 8 paths per scenario |
| `Replication.cycle_log` | each cycle has start_time ≤ end_time | list[CycleRecord] | append-only | ≤ truck_count × cycles_per_shift |
| `Replication.event_log` | event times monotonic | list[Event] | append-only | ≤ ~1500 events per rep |

with_invariants_ratio = 4/4 = 1.00

## §m Doc skeleton (HARD-RULE 9.m, from prompt rubric)

`outputs/README.md` headers (1:1 with prompt §"README.md" 11 items):
1. Install
2. Run
3. Reproduce
4. Conceptual model
5. Assumptions
6. Routing & dispatching
7. Key results
8. Answers to operational questions
9. Bottlenecks
10. Limitations
11. Suggested improvements

`outputs/conceptual_model.md` headers (1:1 with prompt §"Conceptual model design" 6 items):
1. System boundary
2. Entities
3. Resources
4. Events
5. State variables
6. Performance measures
