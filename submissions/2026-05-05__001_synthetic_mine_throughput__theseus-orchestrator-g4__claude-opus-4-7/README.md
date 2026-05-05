# Submission — 001 Synthetic Mine Throughput

| Field | Value |
|---|---|
| Date | 2026-05-05 |
| Benchmark | `001_synthetic_mine_throughput` |
| Harness | `theseus-orchestrator-g4` (forced grade G4) |
| Model | `claude-opus-4-7` |
| Time budget | 45 minutes, 0 interventions |
| Internet | disabled |

## How to install

```bash
pip install simpy numpy pandas pyyaml
```

Python ≥ 3.11 required.

## How to run

From the repository root:

```bash
python submissions/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7/run_experiment.py
```

This produces every required artifact under `outputs/`:

```
outputs/
├── conceptual_model.md
├── README.md
├── results.csv
├── summary.json
└── event_log.csv
```

By default the simulator looks for the benchmark dataset at
`../../benchmarks/001_synthetic_mine_throughput/data/` (relative to this
submission folder).  Pass `--data-dir <PATH>` to override.

## How to reproduce the required scenarios

`run_experiment.py` runs all six required scenarios (`baseline`, `trucks_4`,
`trucks_12`, `ramp_upgrade`, `crusher_slowdown`, `ramp_closed`) plus one
analyst-proposed extra (`loader_n_upgrade`) at 30 replications each.

To restrict replications (e.g., for smoke tests):

```bash
python run_experiment.py --reps 5
```

## Conceptual model

See `outputs/conceptual_model.md` once a run has completed (the same content
is also generated dynamically so it always matches the running model).

## Main assumptions

- Truncated-normal loading and dumping times.
- Multiplicative travel-time noise with CV 0.10 (lower-bounded at 0.5×).
- Closed-loop fleet, no breakdowns or maintenance.
- Trucks all start at `PARK` empty.
- Each replication uses `seed = base_random_seed + replication_index`.

## Routing and dispatching logic

- **Routing.** Dijkstra on per-edge travel time (`distance / speed`) with
  closed edges pruned.  Cached per `(src, dst, speed_factor)` per replication.
- **Dispatching.** After every dump, the truck is dispatched to the loader
  that minimises expected cycle time
  `ECT = travel(curr → loader) + len(queue) × mean_load + mean_load`.

## Key results

See `outputs/README.md` and `outputs/summary.json` after running.

The decision questions (baseline throughput, bottlenecks, fleet sensitivity,
ramp upgrade impact, crusher sensitivity, ramp closure impact) are answered
inline in `outputs/README.md` based on the live simulation summary.

## Bottlenecks

Identified at run time and listed under each scenario's `top_bottlenecks` in
`summary.json`.  In baseline runs, the slow `L_N` loader (slower service +
single capacity) and the capacity-1 main ramp `E03_*` typically dominate.

## Limitations

- No truck breakdowns or operator effects (availability assumed 1.0).
- Bidirectional capacity-1 edges are modelled as two simplex resources
  (allowing simultaneous opposing traffic — a documented simplification).
- Event log records only replication 0 of each scenario for size reasons;
  aggregate metrics still draw on all 30 replications.
- Routing is static once a trip starts; no mid-trip re-routing.

## Suggested improvements

- Add stochastic truck breakdowns / mean-time-between-failures.
- Couple the bidirectional ramp into a single shared resource so that
  opposing traffic genuinely contends.
- Model loader-tip and tipping-bay micro-queues with finer granularity.
- Replace cached Dijkstra with a time-varying shortest path that reacts
  to current edge utilisation.
