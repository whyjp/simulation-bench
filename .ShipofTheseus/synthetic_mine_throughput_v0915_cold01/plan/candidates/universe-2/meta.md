---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 06-universe-2-meta
fingerprint: sha256:u2m-v0915-cold01
prev_fingerprint: sha256:tn06-v0915-cold01
created_at: 2026-05-04T11:19:05Z
---

# Universe 2 — Adapter-first

## Identity

- Theme: input adapters → core simulation → output adapters
- Status: not selected
- Score: 34 / 40

## Architecture lens

External data formats (CSV, YAML, JSON schema) are treated as crossing-the-boundary concerns. `io_adapters/` ports validate-and-convert, `core/` runs the simulation against pure dataclasses, `report/` builds CSV/JSON outputs.

## Why not selected

- More files (3 sub-packages) for the same evaluator score.
- The benchmark scoring criterion 6 weights "reasonable separation" not "strictly layered architecture".
- LoC budget would grow ~30 %.

## What is borrowed back into U1

- `mine_sim/scenario.py` is kept as a small adapter rather than inlining YAML in `experiment.py`.
- summary.json schema validation (test_schema.py) is added — that is the most useful adapter-thinking idea.
