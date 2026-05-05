---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 03-cold-reread
fingerprint: cold-reread-2026-05-05-001-mine-g4
prev_fingerprint: intent-review-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 03 — Cold Re-Read

Re-reading the prompt as if first contact.

- The benchmark is **discrete-event**. Spreadsheet-style models are explicitly disallowed.
- 6 scenarios required. `ramp_closed` requires the simulator to actually fail-over to the bypass via `J7-J8`.
- **30 replications minimum** with seed control and uncertainty reporting (CI95).
- Output schema is fixed: `conceptual_model.md`, `README.md`, `results.csv`, `summary.json`, `event_log.csv`.
- Required CSV columns: `scenario_id`, `replication`, `random_seed`, `total_tonnes_delivered`, `tonnes_per_hour` for results; `time_min`, `replication`, `scenario_id`, `truck_id`, `event_type` for events.
- `summary.json` per scenario must include `replications`, `shift_length_hours`, `total_tonnes_mean`, `tonnes_per_hour_mean`.
- Behavioural checks (auto-graded) hinge on the relative ordering of mean tonnes across scenarios.
- Routing logic is the agent's choice but must be documented and reasonable.
