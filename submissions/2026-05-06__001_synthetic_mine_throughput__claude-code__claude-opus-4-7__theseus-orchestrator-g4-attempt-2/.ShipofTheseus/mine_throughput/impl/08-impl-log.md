---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "08-impl-log (canonical)"
fingerprint: "impl-log-canonical-g4-attempt2-v1"
prev_fingerprint: "plan-review-g4-attempt2-v1"
created_at: "2026-05-06T00:14:00Z"
grade: G4
universe: 1
---

# Phase 08 — Implementation log (canonical, universe-1)

The implementation follows `plan/06-plan.md` (= `plan/candidates/universe-1/06-plan.md`) verbatim with the Da Capo deltas folded in.

## TODO completion

| TODO | Module | Lines | Status | Evidence |
| --- | --- | --- | --- | --- |
| T-001 | scaffold `code/mine/{__init__,topology,scenarios,routing,sim,experiment}.py` | n/a | ✓ | files exist |
| T-002 | `mine.topology.load_topology` | ~190 | ✓ | smoke: 15 nodes loaded; 8 cap-1 edges identified in baseline |
| T-003 | `mine.scenarios.load_all_scenarios` + `apply_overrides` | ~125 | ✓ | smoke: trucks_4 → fleet=4; ramp_closed → E03_UP closed |
| T-004 | `mine.routing.shortest_time_path` | ~30 | ✓ | smoke: PARK→CRUSH path returned; ramp_closed bypass usable |
| T-005 | `mine.sim.MineSim` + `truck_process` + `simulate` | ~270 | ✓ | smoke: 1 rep baseline → 12 400 t throughput |
| T-006 | `mine.experiment.run_all` + `aggregate` + `ci95` | ~240 | ✓ | full run produced 6 scenarios × 30 reps |
| T-007 | `run_experiment.py` + `requirements.txt` | ~70 | ✓ | `python run_experiment.py` returns 0 in 4 s |
| T-008 | `outputs/conceptual_model.md` + `outputs/README.md` | ~430 | ✓ | files exist with all 11 README sections |
| T-009 | top-level convenience copies | n/a | ✓ | files exist |
| T-010 | quality gates: pytest + evaluate_submission | n/a | ✓ | 5/5 pytest + 53/53 evaluator pass |

## Interfaces realised (matching plan §2)

- `Topology` dataclass: `code/mine/topology.py:53-78`
- `ScenarioConfig` dataclass: `code/mine/scenarios.py:14-37`
- `shortest_time_path(graph, src, dst) -> (path, time_min)`: `code/mine/routing.py:14-21`
- `MineSim` class with `truck_process` coroutine: `code/mine/sim.py:79-225`
- `run_all(benchmark_dir, output_dir)`: `code/mine/experiment.py:200-275`

## Da Capo deltas (folded in)

- L1 queue snapshot via `len(loader_resource.queue)` and `len(self.crusher_resource.queue)` populates the `queue_length` column in `event_log.csv`.
- L3 dispatcher signature is closed: `MineSim.pick_loader(current_node) -> str | None` reads only state observable at dispatch time (loader resource users count and graph travel times).
- README §11 "Suggested improvements" cross-checks throughput against an analytical bound (loader-bound vs crusher-bound).

## Bug found and fixed during T-005 (regression)

**Bug:** initial smoke showed `truck_utilisation_mean = 0.0` because the
post-loop assignment of `self.truck_busy[truck_id]` never executes — SimPy
halts coroutines mid-yield at `env.run(until=horizon)`, so any code after
the truck `while True` loop is unreachable when the horizon truncates the
simulation.

**Fix:** accumulate truck busy time *incrementally* alongside each
`yield env.timeout(travel_min | load_min | dump_min)` rather than computing
it from `(active_end - active_start)` at end of process. See
`code/mine/sim.py` lines 153, 175, 200 (incremental adds) and the comment
at the end of `truck_process`.

**Verification:** post-fix smoke shows `truck_utilisation_mean = 0.764` for
baseline rep 0; full run shows mean 0.763 across 30 reps. Sane.

## Final results

```
baseline              tonnes_mean= 12316.7  ci=[12231.7,12401.6]  cycle=30.19min  truck_util=0.763  crusher_util=0.900
trucks_4              tonnes_mean=  7573.3  ci=[7534.2,7612.5]  cycle=24.68min  truck_util=0.924  crusher_util=0.554
trucks_12             tonnes_mean= 12733.3  ci=[12647.1,12819.6]  cycle=43.23min  truck_util=0.539  crusher_util=0.927
ramp_upgrade          tonnes_mean= 12380.0  ci=[12311.8,12448.2]  cycle=30.08min  truck_util=0.765  crusher_util=0.901
crusher_slowdown      tonnes_mean=  6416.7  ci=[6349.4,6483.9]  cycle=56.34min  truck_util=0.484  crusher_util=0.937
ramp_closed           tonnes_mean= 12356.7  ci=[12285.5,12427.8]  cycle=30.13min  truck_util=0.765  crusher_util=0.903
```

All six required scenarios present, all key metrics populated, behavioural
sanity checks (trucks_12 > trucks_4, baseline > trucks_4, ramp_upgrade ≥
0.95 × baseline, crusher_slowdown < baseline, ramp_closed ≤ 1.05 × baseline,
truck saturation plausible) all green per
`results/evaluation_report.json`.
