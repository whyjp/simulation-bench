---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "09"
phase_name: quality-gate
grade: G4
fingerprint: "P09-quality-gate-2026-05-05-001-mine-g4"
prev_fingerprint: "P08-dacapo-flow-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:26:00Z"
verdict: PROCEED
gates_passed: 7
gates_total: 7
rtg_passed: 8
rtg_total: 8
---

# Phase 09 — Quality Gate (7 gates + RTG)

## Static gates (from `intent/04-verification.md`)

| Gate | Check | Result |
| ---- | ----- | ------ |
| G1 imports | `python -c "import mine_sim"` | exit 0 ✅ |
| G2 unit tests | `python -m unittest tests.test_invariants -v` | 4/4 OK ✅ |
| G3 baseline smoke | `python run_experiment.py --quick` | exit 0, all 6 scenarios produced summaries ✅ |
| G4 full run | `python run_experiment.py` | exit 0, 180 reps in 3.4s, all 6 scenarios in outputs/ ✅ |
| G5 invariants | I1 (mass conservation), I2 (resource exclusivity), I3 (monotonic), I4 (bounded queue), I5 (no-deadlock on ramp_closed) — all `check_all` calls returned without raising | ✅ |
| G6 schema | `outputs/summary.json` parses + has `benchmark_id` + `scenarios` dict with 6 keys + each has `replications/shift_length_hours/total_tonnes_mean/tonnes_per_hour_mean` | ✅ |
| G7 behavioural | harness `evaluate_submission.py` reports 53/53 (100%) — includes 6 behavioural checks: trucks_12 > trucks_4, baseline > trucks_4, ramp_upgrade ≥ 0.95×baseline, crusher_slowdown < baseline, ramp_closed ≤ 1.05×baseline, saturation plausible | ✅ |

## RTG (rubric-targeted gates) — from prompt §"Evaluation criteria"

| RTG | Rubric line | Evidence |
| --- | ----------- | -------- |
| RTG-1 conceptual modelling | clear system boundary, sensible entity/resource/event/state, assumptions, limitations, performance measures | `outputs/conceptual_model.md` covers all 6 sub-items ✅ |
| RTG-2 data + topology | reads input files, uses topology meaningfully, calculates routes from graph, handles constrained roads, no hard-coded answers | `data_io.load_inputs`, `graph.build_graph`, `graph.shortest_time_path`, capacity-1 edges as resources ✅ |
| RTG-3 simulation correctness | uses SimPy properly, models cycles, models load/haul/dump/return, queues + constrained resources, throughput from completed dumps | `truck.truck_proc` + `simpy.Resource(capacity=1)` ✅ |
| RTG-4 experimental design | multiple replications, controlled seeds, uncertainty reported, reproducible, stochastic handling | 30 reps, derived seeds, t-CI95, lognormal travel noise ✅ |
| RTG-5 results + interpretation | reports required metrics, answers 6 questions, identifies bottlenecks, explains operational implications | README §7-§9, all 6 questions answered ✅ |
| RTG-6 code quality | clear structure, configurable, separation of model/experiment/analysis | 8 modules, dataclasses, CLI flags ✅ |
| RTG-7 traceability | useful event log, inspectable truck movements, validates queueing | `event_log.csv` 12 cols incl. resource_id + queue_length ✅ |
| RTG-8 efficiency | reasonable runtime, code size | 4.9s wall for 180 reps; ~700 LOC code ✅ |

**Verdict: PROCEED** — all 7 static gates + 8 RTG green. No remediation needed before phase 10 sprint loop.
