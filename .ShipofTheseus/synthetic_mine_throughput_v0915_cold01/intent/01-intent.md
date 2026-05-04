---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 01-intent
fingerprint: sha256:in01-v0915-cold01
prev_fingerprint: sha256:nm00-v0915-cold01
created_at: 2026-05-04T11:15:00Z
---

# Phase 01 — Intent

## One-line goal

Build a SimPy discrete-event ore-haulage simulation for the synthetic mine benchmark 001, run all six required scenarios with 30 replications each, emit the full mandated artefact set, and pass every Simulation Bench evaluator check.

## Mind-map (Ishikawa-style)

```
        Modelling                 Data                Experiment
            \                       \                      \
   conceptual model          nodes/edges/trucks      30 reps × 6 scenarios
   entities/resources        scenario YAML inherits  RNG seed control
   events/state              capacity-bounded edges  CI95 student-t
   assumptions/limits        scenario overrides      uncertainty in summary
                             ↘                           ↙
                              ↘                         ↙
                               ↘                       ↙
                          ────  Throughput simulation ────
                          ↗                                ↘
                Outputs                              Reproducibility
                  /                                       \
   results.csv     summary.json    event_log.csv        seed-deterministic
   conceptual_model.md             README.md            tests
```

## What goes in

- `prompt.md` (task description and operational decision questions)
- `data/{nodes,edges,trucks,loaders,dump_points}.csv` and `data/scenarios/*.yaml`
- Constraints: Python, SimPy DES, no internet, repeatable, reasonable runtime

## What comes out

- `outputs/conceptual_model.md` (model boundary, entities, resources, events, state, assumptions, performance measures)
- `outputs/README.md` (install, run, reproduce, model, results, decisions, limits)
- `outputs/results.csv` (≥ scenario_id, replication, random_seed, total_tonnes_delivered, tonnes_per_hour)
- `outputs/summary.json` (matches `expected/summary_schema.json`; ≥6 scenarios)
- `outputs/event_log.csv` (≥ time_min, replication, scenario_id, truck_id, event_type)
- Source: `mine_sim/` package + `run_experiment.py` + `tests/`
- Submission metadata: `submission.yaml`, `run_metrics.json`, `token_usage.json`, `results/evaluation_report.json`, `TRACE_POINTER.md`

## Hardness sanity check

This is a multi-component benchmark (graph routing, SimPy resources, stochastic experiments, statistical aggregation, scenario sweep, behavioural-check satisfaction). It is **not** trivial (Grade 1) and **not** life-critical (Grade 5).

Initial grade estimate: **G3 (Standard)** — with G4 elements where the predecessor scored 53/53 (we should at least match and prefer to beat behavioural expectations).
