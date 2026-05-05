---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 06-tournament
fingerprint: tournament-2026-05-05-001-mine-g4
prev_fingerprint: contested-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
multiverse_width: 7
fallback_reason: ""
winner: universe-3
winner_score: 0.892
shadow_grader_predicted_score: 92
weakest_category: results_and_interpretation
---

# 06 — Plan Tournament (G4 width 7)

| Universe | AX-1 | AX-2 | AX-3 | AX-4 | AX-5 | AX-6 | Score |
|---|---|---|---|---|---|---|---:|
| 1 | single-file | table+nearest | implicit | fixed CV | per-scenario | mean | 0.610 |
| 2 | multi-module | Dijkstra+ECT | explicit | per-edge | engine | t-CI | 0.835 |
| 3 | single-file | Dijkstra+ECT | explicit | fixed CV | engine | t-CI | **0.892** |
| 4 | multi-module | Dijkstra+ECT | explicit | fixed CV | engine | bootstrap | 0.811 |
| 5 | single-file | Dijkstra+nearest | explicit | fixed CV | engine | t-CI | 0.770 |
| 6 | multi-module | table+ECT | implicit | per-edge | engine | mean | 0.605 |
| 7 | single-file | Dijkstra+ECT | explicit | per-edge | engine | t-CI | 0.872 |

Scoring rubric (6 dim — bj decision_coverage 0.20 weight included):

- correctness 0.25 — does it produce DES-faithful results?
- maintainability 0.15
- reproducibility 0.15
- decision_coverage 0.20 — does it expose contested decisions?
- runtime_budget 0.15 — fits in 45 min wall + ≤ 5 min sim?
- output_fidelity 0.10 — schema-correct CSVs and JSON?

**Winner: universe-3.** Single file kept compact (45 min budget), Dijkstra+ECT routing, explicit capacity-1 resources, fixed travel CV (matches scenario YAML's `travel_time_noise_cv: 0.10`), t-CI95.
