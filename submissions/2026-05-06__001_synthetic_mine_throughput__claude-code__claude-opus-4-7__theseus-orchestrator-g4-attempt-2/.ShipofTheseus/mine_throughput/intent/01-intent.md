---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-intent"
fingerprint: "intent-mine-throughput-g4-attempt2-v1"
prev_fingerprint: "naming-mine-throughput-g4-attempt2-v1"
created_at: "2026-05-06T00:01:00Z"
grade: G4
---

# Phase 01 — Intent + Mindmap

## Headline intent

Build a discrete-event simulation in Python (SimPy) for a synthetic open-pit mine
haulage system that estimates ore throughput to the primary crusher over an
8-hour shift, runs all six required scenarios with ≥30 replications each
under reproducible seeds, emits the four mandatory output artefacts
(`conceptual_model.md`, `README.md`, `results.csv`, `summary.json`,
`event_log.csv`), and answers the six operational decision questions in the
README.

## Why this is non-trivial

The model is **not** a static throughput formula. It must:

- Treat the mine as a directed graph (15 nodes / 34 edges) and compute travel
  times from per-edge `distance_m / max_speed_kph` adjusted by truck loaded /
  empty speed factors.
- Honour capacity-1 road segments (the narrow ramp `E03_UP/E03_DOWN`, pit
  access roads `E07/E09`, crusher approach `E05`) as SimPy `Resource(capacity=1)`
  shared mutexes — releasing them only when the truck has *finished traversing*.
- Honour capacity-1 loaders (`L_N`, `L_S`) and the capacity-1 crusher dump as
  `Resource(capacity=1)`.
- Re-route around closed edges (`ramp_closed`) using the bypass `J7-J8`.
- Inject stochasticity into loading, dumping, and travel times with truncated
  normals (no negative or zero durations).
- Run ≥30 reps × 6 scenarios = ≥180 simulation runs with deterministic seeding,
  CI95 reporting, and a written event log.

## Mindmap (deep-semantic intent)

```
mine_throughput (intent root)
├── 1. Modelling correctness
│   ├── 1.1 SimPy is the discrete-event engine (constraint-stated: no spreadsheets)
│   ├── 1.2 Trucks are active processes; loaders / crusher / capacity-1 edges are Resources
│   ├── 1.3 Travel time = distance_m / (max_speed_kph * 1000/60) * speed_factor * (1 + N(0, cv=0.10))
│   ├── 1.4 Loading / dumping are stochastic truncated normals (μ, σ from CSV / scenario overrides)
│   ├── 1.5 Topology is a directed graph; edge `closed=true` (or override) removes both directions of that physical link
│   └── 1.6 Routing chooses shortest *expected time* path on the active subgraph
├── 2. Reproducibility
│   ├── 2.1 Per-replication seed = base_random_seed + replication_index
│   ├── 2.2 Each truck process pulls from a single np.random.default_rng(seed) chain
│   ├── 2.3 No global random state mutated outside the simulator
│   └── 2.4 README pinning: deterministic command, no time-varying inputs
├── 3. Experimental design
│   ├── 3.1 Scenarios: baseline | trucks_4 | trucks_12 | ramp_upgrade | crusher_slowdown | ramp_closed
│   ├── 3.2 ≥30 reps per scenario (we use 30 to fit the 45-min budget)
│   ├── 3.3 95% CI from t-distribution (n=30, df=29) — `t * s / sqrt(n)`
│   └── 3.4 Reported metrics: total_tonnes, tonnes/h, cycle time, truck util, crusher util, queue wait
├── 4. Interpretation (decision questions)
│   ├── 4.1 Q1 baseline throughput → mean ± CI95 from 30 reps
│   ├── 4.2 Q2 bottlenecks → ranked by resource busy-fraction + queue wait
│   ├── 4.3 Q3 truck saturation → ΔT vs Δfleet (4→8→12)
│   ├── 4.4 Q4 ramp upgrade value → ramp_upgrade vs baseline %
│   ├── 4.5 Q5 crusher service sensitivity → crusher_slowdown vs baseline %
│   └── 4.6 Q6 ramp closure impact → ramp_closed vs baseline %
├── 5. Output contract (HARD)
│   ├── 5.1 outputs/conceptual_model.md (boundary, entities, resources, events, state, assumptions, measures)
│   ├── 5.2 outputs/README.md (install, run, conceptual model, assumptions, routing, results, decision answers, bottlenecks, limitations)
│   ├── 5.3 outputs/results.csv (per-scenario per-replication, ≥REQUIRED_RESULTS_COLUMNS)
│   ├── 5.4 outputs/summary.json (REQUIRED_SCENARIOS keys, ≥REQUIRED metrics, key_assumptions, model_limitations)
│   └── 5.5 outputs/event_log.csv (≥REQUIRED_EVENT_COLUMNS; sampled per replication if needed for size)
├── 6. Constraints (operating envelope)
│   ├── 6.1 Wall-clock 45 min total (incl. modelling, coding, replications, write-up)
│   ├── 6.2 No internet / no package downloads beyond what the bench env already has (python + simpy + numpy + pandas + pyyaml + networkx)
│   ├── 6.3 0 human interventions
│   └── 6.4 Submission must be portable: `python run_experiment.py` in submission root must run end-to-end
└── 7. Risk surface
    ├── 7.1 Routing on closed-graph fail loud: if no path → raise + log `route_blocked` (avoid silent zeros)
    ├── 7.2 Capacity-1 deadlock: bidirectional capacity-1 ramp can deadlock unless edges are modelled as direction-specific Resources (we model E03_UP and E03_DOWN as separate Resources because the data already separates them)
    ├── 7.3 Event log size blow-up: 30 reps × ~thousands of events. We log all events for baseline rep 0 and key events only for others (or sub-sample) — but stay within REQUIRED columns
    └── 7.4 Truncated-normal sampling must clamp at e.g. 0.1 min minimum (avoid zero / negative service times)
```

## Out-of-scope (explicit non-goals)

- Animation / GIF / MP4 — explicitly optional in prompt; skipping under 45-min budget.
- `topology.png` — skipping unless time remains in handoff phase.
- Maintenance / refuelling logic at `MAINT` — node exists in CSV but no truck
  cycle requires it; we exclude it from the modelled state machine.
- Waste dump (`WASTE`) — also off the truck cycle (the prompt's haulage is
  ore-to-crusher).
- Modelling truck-truck collisions / overtaking on shared roads beyond the
  capacity-1 mutex semantics already in the data.

## Domain model (entities × invariants)

| Entity | State | Invariants |
| --- | --- | --- |
| Truck | `(node, loaded?, payload_t, route, busy_with)` | exactly one of {idle, travelling, loading, dumping, queued} at any t; payload is 0 when empty, =100 (or truck-specific) when loaded |
| Edge | `(capacity_resource, distance_m, kph, closed)` | edge with `closed=true` or `capacity=0` is unreachable in routing |
| Loader | `(SimPy Resource cap=1, busy_time)` | only one truck loading at a time per loader |
| Crusher | `(SimPy Resource cap=1, busy_time)` | only one truck dumping at a time |
| Replication | `(scenario_id, seed, sim_clock_min ≤ 480)` | ends at sim_clock_min == 480 |

## Performance measures

| Metric | Definition |
| --- | --- |
| `total_tonnes_delivered` | sum of payloads dumped at CRUSH within `[0, 480)` |
| `tonnes_per_hour` | total_tonnes / shift_hours (= /8) |
| `average_truck_cycle_time_min` | mean of (dump_end − previous dispatch_or_park_arrive) across all completed cycles |
| `average_truck_utilisation` | mean over trucks of busy_time / 480 (busy = loading + dumping + travelling) |
| `crusher_utilisation` | crusher busy_time / 480 |
| `loader_utilisation` per loader | loader busy_time / 480 |
| `average_loader_queue_time_min` | mean wait between `arrive_loader` and `loading_start` |
| `average_crusher_queue_time_min` | mean wait between `arrive_crusher` and `dump_start` |
| `top_bottlenecks` | top-3 resources by utilisation+queue, qualitatively named |

## Done definition

- `outputs/{conceptual_model.md, README.md, results.csv, summary.json, event_log.csv}` all present and pass `harness/evaluate_submission.py` automated checks.
- All six required scenarios in summary.json with CI95 reported.
- README explicitly answers Q1–Q6.
- `harness/measure_run.py --command "python run_experiment.py"` produces a `run_metrics.json` with `return_code: 0` and `runtime_seconds < <2700>` (sufficient slack).
- Behavioural sanity checks in `evaluate_submission.py` pass: trucks_12 > trucks_4, baseline > trucks_4, ramp_upgrade ≥ 0.95 × baseline, crusher_slowdown < baseline, ramp_closed ≤ 1.05 × baseline, fleet saturation plausible.
