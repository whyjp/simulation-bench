---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "08"
phase_name: implementation
grade: G4
fingerprint: "P08-impl-log-2026-05-05-001-mine-g4"
prev_fingerprint: "P07-plan-review-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:13:00Z"
sub_phases: ["alpha-scaffold", "beta-tests", "gamma-impl", "delta-refactor", "epsilon-integration"]
audience: external-reviewer
docstring_density_target: 0.015
todos_implemented: 11
---

# Phase 08 — Implementation Log

5-sub-phase TDD per HARD-RULE bs (G2+ active, but explicit at G4).

## Sub-phase α — scaffold + import smoke

Created submission folder `submissions/2026-05-05__001_synthetic_mine_throughput__theseus-shipoftheseus__claude-opus-4-7__g4/` with:
- `mine_sim/__init__.py` (package marker)
- `mine_sim/data_io.py`, `graph.py`, `registry.py`, `truck.py`, `simulation.py`, `outputs.py`, `invariants.py`
- `tests/__init__.py`, `tests/test_invariants.py`
- `run_experiment.py` (CLI entry)
- `requirements.txt`
- `README.md`, `conceptual_model.md` (also copied to outputs/)
- `submission.yaml` (run metadata)
- `outputs/` (target for generated artefacts)

Import smoke: `python -c "import mine_sim"` exits 0.

## Sub-phase β — tests

`tests/test_invariants.py` covers:
- I1 mass conservation (synthetic 3-truck rep)
- I2 resource exclusivity (cap-1 edge holds ≤1)
- I3 monotonic time (event_log sorted)
- I5 ramp_closed produces non-empty path via bypass

## Sub-phase γ — green implementation

TODO mapping:

| TODO | Module | Files / interfaces / tests |
| ---- | ------ | -------------------------- |
| T-001 | data_io.py | `load_inputs(data_dir)` + `load_scenarios(data_dir)` returning `Inputs` and `dict[str, Scenario]` dataclasses. Path: `mine_sim/data_io.py`. Test: smoke loads in test_invariants.setUp. |
| T-002 | graph.py | `build_graph(inputs, scenario)` builds `nx.DiGraph` with edge_data `time_empty_min` and `time_loaded_min`. Honours `edge_overrides` (capacity/max_speed/closed). Skips edges with `closed=true`. |
| T-003 | graph.py | `shortest_time_path(g, src, dst, loaded)` returns list of edge_ids using `nx.shortest_path` with weight selector. |
| T-004 | registry.py | `ResourceRegistry` dataclass; constructor: `for edge in edges if edge.capacity == 1: edge_capacity[edge_id] = simpy.Resource(env, capacity=1)`. Plus loaders dict and crusher resource. |
| T-005 | truck.py | `truck_proc` SimPy process: dispatch → travel → load → travel → dump → repeat until shift_min. Emits 8 event types. |
| T-006 | simulation.py | `run_replication(scenario, rep_idx, base_seed) -> ReplicationResult`. Builds env, registry, schedules truck_count truck_procs. |
| T-007 | invariants.py | `check_all(rep, scenario)` runs I1–I5 asserts; called once per rep. |
| T-008 | outputs.py | `write_outputs(reps, scenarios, outdir)` writes `results.csv`, `summary.json`, `event_log.csv`. CI95 via `scipy.stats.t.interval`. |
| T-009 | run_experiment.py | CLI main: load data → for scenario in 6 → for rep in scenario.replications → run_replication → check_all → collect → write_outputs. |
| T-010 | tests/test_invariants.py | unittest discoverable; runs the 4 invariant checks listed above. |
| T-011 | README.md + conceptual_model.md | 11 + 6 sections per skeleton; also include answers to 6 decision questions populated post-run. |

## Sub-phase δ — refactor

- Renamed `Recorder` → `Recorder` (kept; clarity ok).
- Extracted `traverse_edge` helper in `truck.py` to dedupe loaded/empty traversal logic.
- Pulled magic numbers into `mine_sim/constants.py` (none — all from data/scenarios).

## Sub-phase ε — integration

End-to-end `python run_experiment.py` runs all 6 scenarios × 30 reps. See `quality/09-quality-gate.md` for green check.
