---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "01-intent"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-intent-v0915-cold02
prev_fingerprint: sha256-naming-v0915-cold02-2026-05-04
created_at: 2026-05-04T00:00:01Z
---

# Phase 01 — Intent

## What

Build a SimPy discrete-event simulation that estimates ore throughput to the
primary crusher in a synthetic open-pit mine over an 8-hour shift, run the
six required scenarios (`baseline`, `trucks_4`, `trucks_12`, `ramp_upgrade`,
`crusher_slowdown`, `ramp_closed`) with ≥30 replications each, and produce
the artifacts required by `harness/evaluate_submission.py`.

## Why

This is benchmark `001_synthetic_mine_throughput` — the agent is judged on
conceptual modelling, topology handling, SimPy correctness, experimental
design (seeded replications + CIs), result interpretation, and output
auditability (event log).

## Mind-map (top of mind)

- **Topology**: directed graph over 15 nodes, ~34 edges; ramp `E03_UP/DOWN`
  is the intended bottleneck (capacity 1).
- **Resources**: 2 loaders (`L_N`, `L_S`), 1 crusher (`D_CRUSH`),
  capacity-constrained edges (`E03_UP/DOWN`, `E05_TO/FROM_CRUSH`,
  pit roads `E07/E09`).
- **Trucks**: up to 12 trucks × 100 t payload, empty/loaded speed factors.
- **Routing**: shortest-time over current open edges, recomputed if a
  scenario closes edges (`ramp_closed`).
- **Stochasticity**: truncated-normal load/dump times; travel-time noise
  CV 0.10.
- **Outputs**: `results.csv`, `summary.json`, `event_log.csv`,
  `conceptual_model.md`, `README.md`.
- **Reproducibility**: derive per-replication seed from
  `base_random_seed + replication_index`.

## Success criteria

- All 6 scenarios produce ≥30 replications.
- `evaluate_submission.py` automated checks: ≥ 18/18 pass, all behavioural
  checks pass.
- Behaviour: `trucks_12 > baseline > trucks_4`, `crusher_slowdown <
  baseline`, `ramp_upgrade ≥ 0.95·baseline`, `ramp_closed ≤ 1.05·baseline`,
  saturation `(trucks_12 - baseline) ≤ 1.25·(baseline - trucks_4)`.
- summary.json validates against `expected/summary_schema.json`.
- event_log.csv covers truck movements with valid node IDs.
