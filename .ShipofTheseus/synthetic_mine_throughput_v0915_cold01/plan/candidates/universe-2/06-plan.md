---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-2-plan
fingerprint: sha256:u2p-v0915-cold01
prev_fingerprint: sha256:u2m-v0915-cold01
created_at: 2026-05-04T11:19:10Z
---

# Universe 2 — Plan (adapter-first)

## Module shape

| Layer | Module | Responsibility |
| --- | --- | --- |
| io_adapters | `io_adapters/csv_loader.py` | parse + validate nodes/edges/trucks/loaders/dump_points CSVs |
| io_adapters | `io_adapters/scenario_loader.py` | YAML + inheritance |
| io_adapters | `io_adapters/schema.py` | jsonschema validation of summary.json + scoring_rules.yaml roundtrip |
| core | `core/topology.py` | pure graph (no IO, no pandas) |
| core | `core/simulation.py` | SimPy core (no logging adapter dep) |
| core | `core/resources.py` | resource pool builder |
| core | `core/entities.py` | truck process + dispatcher |
| report | `report/csv_writer.py` | results.csv + event_log.csv |
| report | `report/summary_writer.py` | summary.json |
| report | `report/markdown_writer.py` | conceptual_model.md, README.md |
| cli | `run_experiment.py` | wire it together |

## Inter-layer interfaces

```
io_adapters → core (read-only, dataclass handover)
core → report (read-only, dataclass handover)
cli → all (composes layers)
```

## Tradeoffs vs Universe 1

- (+) Schema validation lives at the boundary (cleaner)
- (+) Each layer is independently testable
- (−) 11 modules vs 7
- (−) ≥ 250 extra LoC for adapter glue
- (−) Two-step truck-event flow (event → DTO → CSV) is overkill for ≈ 285 k events

## Why selected ideas survive in U1

- jsonschema validation → `tests/test_schema.py`
- Schema-first scenario loader → `mine_sim/scenario.py` is thin enough already

The adapter lens does not justify the structural cost for a 6-scenario benchmark.
