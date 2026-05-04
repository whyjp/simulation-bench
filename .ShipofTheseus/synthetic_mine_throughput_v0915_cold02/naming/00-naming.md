---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "00-naming"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-naming-v0915-cold02-2026-05-04
prev_fingerprint: null
created_at: 2026-05-04T00:00:00Z
---

# Phase 00 — Naming

## Project name

`synthetic_mine_throughput_v0915_cold02`

## Branch

`submission/2026-05-04-shipoftheseus-v0915-cold02`

## Submission folder

`submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold02`

## Module / package naming

- Top-level package: `mine_sim` (in `submissions/<dir>/mine_sim/`)
- Sub-modules:
  - `mine_sim.topology`     — graph loading, route/path resolution
  - `mine_sim.scenario`     — scenario YAML loading and inheritance
  - `mine_sim.model`        — SimPy simulation core (truck process, resources)
  - `mine_sim.experiment`   — replication driver and seed control
  - `mine_sim.metrics`      — KPI aggregation, CI computation
  - `mine_sim.io`           — output writers (results.csv, event_log.csv, summary.json)

## Output artifacts (submission)

- `conceptual_model.md`
- `README.md`
- `results.csv`
- `summary.json`
- `event_log.csv`
- `run_experiment.py` (entry point)
- `mine_sim/` (package)
- `requirements.txt`

## Naming rules applied

- snake_case for python modules and CSV columns
- scenario_id values match scenario YAML filenames exactly
- node_id / edge_id values match input data exactly
- event_type taxonomy: `dispatch`, `arrive_loader`, `load_start`, `load_end`,
  `arrive_crusher`, `dump_start`, `dump_end`, `arrive_park`, `route_blocked`
