---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "00-naming"
fingerprint: "naming-mine-throughput-g4-attempt2-v1"
prev_fingerprint: null
created_at: "2026-05-06T00:00:00Z"
grade: G4
project_slug: mine_throughput
---

# Phase 00 — Naming

## Project name

`mine_throughput`

Slug for the simulation-bench benchmark `001_synthetic_mine_throughput`.

## Working title

**Synthetic Mine Throughput — Discrete-Event Simulation (SimPy)**

## Submission directory

`submissions/2026-05-06__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__theseus-orchestrator-g4-attempt-2/`

Per `submissions/README.md` taxonomy: `<YYYY-MM-DD>__<benchmark_id>__<harness>__<model>[__<run_tag>]`.

| Segment | Value |
| --- | --- |
| date | 2026-05-06 |
| benchmark_id | 001_synthetic_mine_throughput |
| harness | claude-code |
| model | claude-opus-4-7 |
| run_tag | theseus-orchestrator-g4-attempt-2 |

## Branch

`submissions/2026-05-06__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__theseus-orchestrator-g4-attempt-2`

## Module / package naming (used in phase 06 plan)

Code package: `mine` (single Python package under `code/`).

| Module | Responsibility |
| --- | --- |
| `mine.topology` | Load nodes/edges/loaders/dump_points; build directed graph; route + travel-time helpers. |
| `mine.scenarios` | Load + merge scenario YAMLs (inheritance, overrides). |
| `mine.routing` | Shortest-time routing with capacity-aware fallbacks; ramp-closed reroute. |
| `mine.sim` | SimPy model — trucks as processes, loaders + crusher + capacity-1 edges as resources, event log emission. |
| `mine.experiment` | Replication driver, seed control, results aggregation, summary.json builder. |

## Output artefacts (submission contract — `outputs/`)

- `conceptual_model.md`
- `README.md`
- `results.csv`
- `summary.json`
- `event_log.csv`

## Naming invariants (enforced through plan + impl)

- `scenario_id` matches the YAML filename without extension.
- `random_seed` per replication = `base_random_seed + replication_index` (deterministic, reproducible).
- Event types are a closed enum: `dispatched`, `arrive_loader`, `loading_start`, `loading_end`, `arrive_crusher`, `dump_start`, `dump_end`, `arrive_park`, `route_blocked`.
