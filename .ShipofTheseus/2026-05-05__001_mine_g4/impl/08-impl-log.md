---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 08-impl-log
fingerprint: impl-2026-05-05-001-mine-g4
prev_fingerprint: plan-review-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
audience: external-reviewer
---

# 08 — Implementation Log

All work landed in `submissions/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7/`.

## TODO ID coverage

| ID | Files | Tests | Interfaces |
|---|---|---|---|
| **T-001** Loaders + dataclasses | `run_experiment.py` (M-1 LOAD section, lines 1-180) | `_smoke` run + `python harness/measure_run.py` runtime 0 errors | Public: `Node`, `Edge`, `Truck`, `Loader`, `DumpPoint`, `load_nodes`, `load_edges`, `load_trucks`, `load_loaders`, `load_dumps`, `load_scenarios` |
| **T-002** Graph + Dijkstra | `run_experiment.py` (M-2 GRAPH, M-3 ROUTE, lines 181-260) | `ramp_closed` returns finite throughput → bypass route used | Public: `build_scenario_edges`, `edge_travel_minutes`, `build_adjacency`, `dijkstra` |
| **T-003** Capacity-1 edge resources | `run_experiment.py` (M-4 SIM, lines 290-370) | Crusher utilisation ~0.93 in baseline matches expected bottleneck | Public: `EdgeRuntime`, `LoaderRuntime`, `CrusherRuntime`; per-edge `simpy.Resource(capacity)` |
| **T-004** SimPy `truck_process` | `run_experiment.py` (lines 525-630) | 8 trucks × 30 reps × 8 h baseline → ~12,600 t (sanity bound) | Public: `MineSim.truck_process`, `MineSim.travel` |
| **T-005** Dispatcher (nearest ECT) | `run_experiment.py` (lines 670-705) | Loader L_N/L_S utilisation roughly balanced; ramp_upgrade ≈ baseline (correctly identifies crusher as binding) | Public: `MineSim.choose_loader` |
| **T-006** Replication driver | `run_experiment.py` (M-5 EXPT, lines 770-820) | 7 scenarios × 30 reps = 210 result rows produced | Public: `run_one_scenario`, `derive_scenario_for` |
| **T-007** Stats aggregation | `run_experiment.py` (M-6 STATS, lines 825-940) | `summary.json` validates schema: `benchmark_id`, `scenarios`, `key_assumptions`, `model_limitations`, `additional_scenarios_proposed` all present | Public: `mean_ci95`, `aggregate_summary`, `_t_ppf_975` |
| **T-008** Writers | `run_experiment.py` (M-7 IO, lines 945-1100) | `evaluate_submission.py` finds all 5 outputs, all required columns, all required schema keys | Public: `write_results_csv`, `write_event_log`, `write_summary_json`, `write_conceptual_model`, `write_outputs_readme` |
| **T-009** Behavioural sanity | enforced by `evaluate_submission.py` rather than self-check | 57/57 automated checks pass (incl. all 4 behavioural + saturation) | n/a — verified externally |

## Module structure

A single-file `run_experiment.py` keeps the diff legible inside the time
budget.  Logical modules are demarcated by section headers `M-1 LOAD ...
M-7 IO`.  Each section has clear public interfaces (see TODO table) and is
tested via the run path (`measure_run.py` exit code 0 + 57/57 evaluator
checks + 5/5 pytest public tests).

## Bug fix log (during implementation)

- Initial draft used `ldr.loader_id` inside `choose_loader`, but
  `LoaderRuntime` carries the spec at `ldr.spec.loader_id`.  Smoke-test
  caught it on the first scenario; one-line fix.
