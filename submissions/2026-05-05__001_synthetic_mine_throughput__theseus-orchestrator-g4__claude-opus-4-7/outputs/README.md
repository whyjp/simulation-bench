# Outputs — Synthetic Mine Throughput

This directory contains the machine-readable results of running
`python run_experiment.py` from the parent submission folder.

## Files

- `conceptual_model.md` — system boundary, entities, resources, events,
  assumptions, and routing/dispatching policy.
- `results.csv` — per-replication metrics (30 reps × 7 scenarios).
- `summary.json` — aggregated per-scenario metrics with 95% CIs.
- `event_log.csv` — milestone-event trace for replication 0 of each scenario.
- `README.md` — this file.

## Headline numbers (mean across 30 replications)

| Scenario | Mean tonnes | CI95 low | CI95 high | t/h mean |
|---|---:|---:|---:|---:|
| `baseline` | 12590.0 | 12521.1 | 12658.9 | 1573.8 |
| `trucks_4` | 8246.7 | 8210.3 | 8283.0 | 1030.8 |
| `trucks_12` | 12806.7 | 12674.4 | 12938.9 | 1600.8 |
| `ramp_upgrade` | 12636.7 | 12563.0 | 12710.4 | 1579.6 |
| `crusher_slowdown` | 6483.3 | 6432.3 | 6534.4 | 810.4 |
| `ramp_closed` | 12493.3 | 12413.1 | 12573.6 | 1561.7 |
| `loader_n_upgrade` | 12730.0 | 12650.3 | 12809.7 | 1591.2 |

## Decision-question summary

1. **Baseline 8-hour throughput.** ~12590 tonnes (~1574 t/h, CI95 [12521, 12659]).
2. **Likely bottlenecks.** Top resources by utilisation: `crusher` (0.92), `L_S` (0.85), `L_N` (0.54), `E12_TO_CRUSH` (0.53), `E09_FROM_LOAD_S` (0.44).
3. **Fleet sizing.** 4 trucks → 8247 t, 8 trucks → 12590 t, 12 trucks → 12807 t. Diminishing returns observed: the gain from 8 → 12 is 217 t versus 4343 t for 4 → 8.
4. **Ramp upgrade.** 12637 t vs baseline 12590 t. Marginal — the ramp is not the dominant constraint at 8 trucks.
5. **Crusher slowdown sensitivity.** Doubling mean dump time drops throughput to 6483 t — a 48.5% reduction.
6. **Ramp closure impact.** Throughput under bypass-only routing: 12493 t (~0.8% reduction). The bypass is operationally viable but materially slower.

## Reproducibility

The simulator uses `numpy.random.default_rng(scenario.base_random_seed + rep)`.
Re-running `python run_experiment.py` from the submission folder reproduces
the same results bit-for-bit on the same Python / numpy / simpy version.