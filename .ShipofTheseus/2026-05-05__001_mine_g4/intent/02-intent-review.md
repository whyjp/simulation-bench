---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 02-intent-review
fingerprint: intent-review-2026-05-05-001-mine-g4
prev_fingerprint: intent-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 02 — Intent Review

Review of `01-intent.md`.

| Risk | Mitigation |
|---|---|
| Forgetting the bypass route under `ramp_closed` | Build the routing graph dynamically per scenario, removing closed edges. |
| Static / non-DES "spreadsheet" model | Use SimPy `Resource` for loaders, crusher, capacity-1 road segments. |
| Hard-coded answers | Drive every metric off the simulated event stream. |
| No CI reporting | Aggregate per-replication tonnes; report mean and 95% CI via t-distribution. |
| Saturation behaviour failing | Loader queue contention (single loader per face) plus capacity-1 ramp ensures saturation as fleet grows. |
| `ramp_upgrade` not improving | Removing the ramp capacity-1 constraint and increasing speed should help; verify in sprint loop. |

Intent locked.
