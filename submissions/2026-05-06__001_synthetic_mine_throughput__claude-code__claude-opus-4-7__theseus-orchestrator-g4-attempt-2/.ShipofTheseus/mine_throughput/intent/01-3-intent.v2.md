---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-3-intent.v2 (refresh-2)"
fingerprint: "intent-r2-3-g4-attempt2-v1"
prev_fingerprint: "intent-r2-2-g4-attempt2-v1"
created_at: "2026-05-06T00:08:30Z"
grade: G4
---

# Refresh-2.3 — Failure modes (locked)

F1–F9 from refresh-1 stand. Added critic-driven entries:

| F# | Failure | Mitigation |
| --- | --- | --- |
| F10 | summary.json `total_tonnes_mean` for a scenario equals zero (all replications produced no completed dumps) — likely indicates a routing bug | smoke test: baseline 1 rep prints throughput; if 0, halt before full run |
| F11 | Behavioural sanity check fails because trucks_12 ≈ trucks_4 (saturation too aggressive) — not actually possible on this geometry, but defensive | report-only |
| F12 | top_bottlenecks empty list in summary.json | always at least 1 entry from utilisation ranking |
