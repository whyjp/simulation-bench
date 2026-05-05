---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 09-quality-gate
fingerprint: quality-2026-05-05-001-mine-g4
prev_fingerprint: impl-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
overall_verdict: proceed
---

# 09 — Quality Gate (7 static + RTG)

| # | Gate | Verdict | Evidence |
|---|---|---|---|
| 1 | Required output files exist | **PASS** | `output_exists_*` all green in `evaluation_report.json`. |
| 2 | Required `results.csv` columns present | **PASS** | `results_has_*` all green. |
| 3 | Required `event_log.csv` columns present | **PASS** | `event_log_has_*` all green. |
| 4 | `summary.json` schema (per scenario keys) | **PASS** | All 6 scenarios + key_assumptions/model_limitations populated. |
| 5 | All 4 behavioural checks pass | **PASS** | trucks_12 > trucks_4, ramp_upgrade ≥ 0.95 baseline, crusher_slowdown < baseline, ramp_closed ≤ 1.05 baseline. |
| 6 | Saturation check | **PASS** | Δ(8→12) = 217 t vs Δ(4→8) = 4,343 t → ratio 0.05 ≪ 1.25. |
| 7 | Runtime ≤ 5 min | **PASS** | 1.48 s wall (full 7 scenarios × 30 reps). |
| RTG-1 | Conceptual model with system boundary, entities, resources, events, state, assumptions, performance measures | **PASS** | `outputs/conceptual_model.md` covers all 7 sections. |
| RTG-2 | Reads provided input files, uses topology, computes routes | **PASS** | Dijkstra over `edges.csv` graph, per-scenario edge overrides applied. |
| RTG-3 | Genuine SimPy DES (not spreadsheet) | **PASS** | `simpy.Environment`, `Resource(1)` for loaders / crusher / capacity-1 edges, `truck_process` generator. |
| RTG-4 | ≥ 30 replications + seed control + uncertainty | **PASS** | 30 reps × 7 scenarios; t-CI95 in `summary.json`. |
| RTG-5 | Decision questions answered | **PASS** | Inline in `outputs/README.md` with figures from the live summary. |
| RTG-6 | Code quality + reproducibility | **PASS** | Single-file with clearly delineated modules; `pip install simpy numpy pandas pyyaml`; deterministic seeds. |
| RTG-7 | Auditable event log | **PASS** | `event_log.csv` with milestone events (dispatch, load_start, load_end, dump_start, dump_end). |

**Verdict: proceed.** Sprint loop entered for budget saturation.
