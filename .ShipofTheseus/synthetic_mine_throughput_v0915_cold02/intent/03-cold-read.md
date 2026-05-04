---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "03-cold-read"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-cold-read-v0915-cold02
prev_fingerprint: sha256-intent-review-v0915-cold02
created_at: 2026-05-04T00:00:03Z
---

# Phase 03 — Cold Re-read

A reader unfamiliar with this conversation, opening the project as-is, would see:

## Inputs (`benchmarks/001_synthetic_mine_throughput/`)

- `prompt.md` — agent task description (470 lines).
- `data/nodes.csv` — 14 nodes incl. PARK, J1..J8, LOAD_N, LOAD_S, CRUSH, WASTE, MAINT.
- `data/edges.csv` — 34 directed edges (paired in/out for most).
- `data/trucks.csv` — 12 trucks T01..T12, payload 100 t.
- `data/loaders.csv` — `L_N` (mean 6.5 min) and `L_S` (mean 4.5 min).
- `data/dump_points.csv` — `D_CRUSH` (3.5 min) and `D_WASTE` (4.0 min).
- `data/scenarios/*.yaml` — 6 scenarios; non-baseline use `inherits: baseline`.

## Required outputs (per `expected/scoring_rules.yaml`)

- `conceptual_model.md`, `README.md`
- `results.csv` with columns: `scenario_id, replication, random_seed, total_tonnes_delivered, tonnes_per_hour`
- `summary.json` per `expected/summary_schema.json` (benchmark_id, scenarios{required×6}, key_assumptions, model_limitations)
- `event_log.csv` with columns: `time_min, replication, scenario_id, truck_id, event_type`

## Behavioural checks (from `evaluate_submission.py`)

- `trucks_12 > trucks_4`
- `baseline > trucks_4`
- `ramp_upgrade ≥ 0.95 · baseline`
- `crusher_slowdown < baseline`
- `ramp_closed ≤ 1.05 · baseline`
- `truck_count_saturation_plausible`: `(trucks_12 - baseline) ≤ 1.25·(baseline - trucks_4)`

## What is NOT given

- A reference SimPy implementation (this is the agent's job).
- A topology PNG (optional).
- Any expected numerical answers (the harness checks shape, not values).

## What this means for the build

- Code must read CSVs and YAMLs *generically* (no hard-coded answers).
- Routing must use the graph at simulation time (so `ramp_closed` reroutes
  via bypass).
- Output schema is rigid; column names must be exact.
