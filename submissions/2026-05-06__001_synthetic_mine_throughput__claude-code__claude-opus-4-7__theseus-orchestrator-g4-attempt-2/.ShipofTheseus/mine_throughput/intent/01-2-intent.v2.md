---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-2-intent.v2 (refresh-2)"
fingerprint: "intent-r2-2-g4-attempt2-v1"
prev_fingerprint: "intent-r2-1-g4-attempt2-v1"
created_at: "2026-05-06T00:08:15Z"
grade: G4
---

# Refresh-2.2 — Contracts (locked)

C1–C9 from refresh-1 stand. Added:

| Contract | Statement |
| --- | --- |
| C10 | `top_bottlenecks` in summary.json is a list of objects: `[{"resource_id": <str>, "kind": "loader|crusher|edge", "utilisation": <float>, "average_queue_min": <float>}, ...]` length ≤ 3. |
| C11 | `loader_utilisation` in summary.json is a dict `{loader_id: float}`. |
| C12 | `additional_scenarios_proposed` is a list (may be empty). We propose `loader_speedup` (μ_load × 0.7) as one optional addition, but only run it if budget allows. |
| C13 | All emitted floats are finite — no inf, no nan. Safe-cast helper used at JSON-write time. |
