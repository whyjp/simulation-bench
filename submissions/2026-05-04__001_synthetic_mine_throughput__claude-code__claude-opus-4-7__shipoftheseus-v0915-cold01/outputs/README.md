# Outputs — Synthetic Mine Throughput (v0915)

This directory contains the machine-readable artefacts produced by
`run_experiment.py`.

## Files

| File | Purpose |
|------|---------|
| `results.csv` | Per-(scenario, replication) row, 180 rows for the full sweep |
| `summary.json` | Per-scenario aggregates with 95 % CI Student-t |
| `event_log.csv` | Per-event truck trace (~285 000 rows) |
| `conceptual_model.md` | Conceptual model design (system boundary, entities, resources, events, state, assumptions, performance measures) |
| `README.md` | This file |

## Quick reference: key results

| Scenario | Total tonnes (mean) | t/h (mean) | Crusher util | Mean cycle (min) |
|----------|--------------------:|-----------:|-------------:|-----------------:|
| `baseline` (8 trucks) | 12 973.3 | 1621.67 | 0.943 | 30.08 |
| `trucks_4` | 7 916.7 | 989.58 | 0.573 | 24.56 |
| `trucks_12` | 13 496.7 | 1687.08 | 0.989 | 43.47 |
| `ramp_upgrade` | 13 020.0 | 1627.50 | 0.943 | 29.98 |
| `crusher_slowdown` | 6 860.0 | 857.50 | 0.998 | 56.31 |
| `ramp_closed` | 12 990.0 | 1623.75 | 0.945 | 30.09 |

For full 95 % CI bounds, edge utilisations, and the top-5 bottleneck rank per
scenario, see `summary.json`.

## Reproducing

From the submission root:

```bash
python run_experiment.py
```

This regenerates all files in this directory deterministically from the seed
`12345 + 1000 * scenario_idx + replication_idx`.
