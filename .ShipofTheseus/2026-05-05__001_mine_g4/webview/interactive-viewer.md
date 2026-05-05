---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 13-interactive-viewer
fingerprint: viewer-2026-05-05-001-mine-g4
prev_fingerprint: webview-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 13 — Interactive Viewer (project output observability)

The submission produces these observable artifacts:

| Surface | Where | What |
|---|---|---|
| Run log | `submissions/.../run_metrics.json` `stdout_tail` | One line per scenario start + final JSON summary. |
| Aggregated KPIs | `submissions/.../outputs/summary.json` `scenarios.<id>` | Mean tonnes, t/h, CIs, utilisations, queue times, `top_bottlenecks`. |
| Per-rep raw data | `submissions/.../outputs/results.csv` (210 rows) | Reproducible per-replication metrics. |
| Decision narrative | `submissions/.../outputs/README.md` | Live answers to the 6 decision questions. |
| Event audit trail | `submissions/.../outputs/event_log.csv` (~4 k rows) | Milestone events for replication 0 of every scenario. |
| Conceptual model | `submissions/.../outputs/conceptual_model.md` | Boundary, entities, resources, events, state, assumptions, performance measures. |
| Evaluator report | `submissions/.../results/evaluation_report.json` | 57/57 automated checks PASS. |
