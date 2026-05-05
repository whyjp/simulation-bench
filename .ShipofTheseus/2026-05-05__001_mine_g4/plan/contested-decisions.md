---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 06-contested-decisions
fingerprint: contested-2026-05-05-001-mine-g4
prev_fingerprint: decisions-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 06 — Contested Decisions Driving the Multiverse

| Axis | Question | Variant A | Variant B |
|---|---|---|---|
| AX-1 | Module split | Single-file `run_experiment.py` (compact) | Multi-module `sim/` package |
| AX-2 | Routing/dispatch | Pre-computed shortest-time table + nearest loader | Online Dijkstra + queue-aware ECT |
| AX-3 | Capacity-1 edges | Implicit (reduced speed) | Explicit `simpy.Resource(1)` per edge |
| AX-4 | Stochasticity | Fixed CV across edges | Per-edge / per-loader CV |
| AX-5 | Output strategy | One pass per scenario | Single multi-scenario engine |
| AX-6 | Statistics | Plain mean | Mean + Student-t CI95 |

The 7 universes below pick varying combinations.
