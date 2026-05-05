---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: plan
grade: G4
fingerprint: "P06-plan-canonical-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-tournament-01-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:11:30Z"
multiverse_width: 3
multiverse_width_default: 7
fallback_reason: "G4 default 7 → 3 (45-min budget cap, HARD-RULE 9.f)"
winner_universe: 1
direct_measurement_ratio: 0.857
reconstruct_justified_ratio: 1.0
with_invariants_ratio: 1.0
data_topology_grade: A
mindmap_quality_grade: A
modules: 8
todo_count: 11
mermaid_diagrams: 1
---

# Phase 06 — Canonical Plan (anonymised universe-1 winner)

This is the **canonical** plan that phase 08 implements. Identical content to `plan/candidates/universe-1/06-plan.md` (winner of tournament-01) with universe identifier removed and downstream-tracker fingerprints chained.

## Module layout

```
submissions/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4/
├── run_experiment.py
├── requirements.txt
├── README.md (also copied to outputs/)
├── conceptual_model.md (also copied to outputs/)
├── mine_sim/
│   ├── __init__.py
│   ├── data_io.py
│   ├── graph.py
│   ├── registry.py
│   ├── truck.py
│   ├── simulation.py
│   ├── outputs.py
│   └── invariants.py
├── tests/
│   ├── __init__.py
│   └── test_invariants.py
└── outputs/
    ├── conceptual_model.md
    ├── README.md
    ├── results.csv
    ├── summary.json
    └── event_log.csv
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

## Module interfaces

```python
# data_io.py
def load_inputs(data_dir: Path) -> Inputs                       # nodes, edges, trucks, loaders, dumps
def load_scenarios(data_dir: Path) -> dict[str, Scenario]       # YAML inheritance resolved

# graph.py
def build_graph(inputs: Inputs, scenario: Scenario) -> nx.DiGraph
def shortest_time_path(g, src, dst, loaded: bool) -> list[str]  # returns list of edge_ids

# registry.py
@dataclass
class ResourceRegistry:
    loaders: dict[str, simpy.Resource]
    crusher: simpy.Resource
    edge_capacity: dict[str, simpy.Resource]   # cap-1 edges
    busy_time: dict[str, list[tuple[float,float]]]   # for utilisation

# truck.py
def truck_proc(env, truck_id, scenario, registry, recorder, rng)

# simulation.py
def run_replication(scenario, rep_idx: int, base_seed: int) -> ReplicationResult

# outputs.py
def write_outputs(all_results: list[ReplicationResult], scenarios: dict, outdir: Path)

# invariants.py
def check_all(rep: ReplicationResult, scenario: Scenario) -> None   # raises on violation
```

## TODO DAG (T-001 .. T-011)

| ID | Title | Depends on | Done-when |
| -- | ----- | ---------- | --------- |
| T-001 | data_io.load_inputs + load_scenarios | — | inputs + 6 scenarios load with overrides applied |
| T-002 | graph.build_graph | T-001 | DiGraph with edge times = distance / (max_speed_kph × 1000/60) × loaded_factor |
| T-003 | graph.shortest_time_path | T-002 | networkx.shortest_path on weight=time_loaded_or_empty |
| T-004 | registry.ResourceRegistry | T-001 | Resource(capacity=1) for every cap-1 edge + each loader + crusher |
| T-005 | truck.truck_proc | T-002, T-003, T-004 | Generator that emits 8 event types per cycle |
| T-006 | simulation.run_replication | T-005 | One rep returns ReplicationResult with tonnes + cycle_log + event_log |
| T-007 | invariants.check_all | T-006 | I1-I5 raise AssertionError on violation |
| T-008 | outputs.write_outputs | T-006 | results.csv + summary.json + event_log.csv (UTF-8) |
| T-009 | run_experiment.main | T-006, T-008 | `python run_experiment.py` → all 6 scenarios × 30 reps in outputs/ |
| T-010 | tests/test_invariants.py | T-006, T-007 | unittest passes |
| T-011 | README.md + conceptual_model.md | T-009 | written to outputs/ with answers to 6 decision questions |

## §l Measurement contract

(carried forward from universe-1 winner — see frontmatter for ratios)

## §w Data structure invariants table

| Structure | Invariants | Topology | Access | Bounds |
| --------- | ---------- | -------- | ------ | ------ |
| `ResourceRegistry.edge_capacity` | every cap-1 edge has Resource | dict[edge_id → Resource(capacity=1)] | O(1) request/release | ≤ 8 entries |
| `Scenario.precomputed_paths` | non-empty list of edge_ids | dict[(src,dst) → list[edge_id]] | O(1) lookup | 4 origin × 2 loaders + returns ≤ 8 |
| `Replication.cycle_log` | start_time ≤ end_time | list[CycleRecord] | append-only | ≤ trucks × cycles_per_shift |
| `Replication.event_log` | times monotonic non-decreasing | list[Event] | append-only | ≤ ~1500/rep |

## §m Doc skeleton

(README.md 11 sections + conceptual_model.md 6 sections — see universe-1 plan)
