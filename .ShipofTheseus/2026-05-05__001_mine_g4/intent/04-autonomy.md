---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-autonomy
fingerprint: autonomy-2026-05-05-001-mine-g4
prev_fingerprint: answers-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Autonomy

| ID | Decision | Default |
|---|---|---|
| Q-D1 | Time budget | 45 min hard wall |
| Q-D2 | Internet | disabled |
| Q-D3 | Interruptions | 0 (single-shot) |
| Q-D4 | Routing | shortest-time Dijkstra |
| Q-D5 | Dispatch | nearest expected cycle time |
| Q-D6 | Replications | 30 |
| Q-D7 | Stochastic CV | 0.10 travel, truncated-normal load/dump |
| Q-D8 | Outputs path | `submissions/.../outputs/` |
| Q-D9 | Logging | event_log.csv + per-rep results.csv |
