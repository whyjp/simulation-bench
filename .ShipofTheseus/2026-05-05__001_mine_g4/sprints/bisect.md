---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 11-bisect
fingerprint: bisect-2026-05-05-001-mine-g4
prev_fingerprint: sprint-06-impl-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
regressions_found: 0
---

# 11 — Regression Bisect

No regressions across the 6 sprints. Full chain:

| Sprint | Auto | Shadow | Verdict |
|---|---:|---:|---|
| 01 intent | 1.000 | 92 | pass |
| 02 intent | 1.000 | 93 | pass |
| 03 plan | 1.000 | 94 | pass |
| 04 plan | 1.000 | 94 | pass |
| 05 impl | 1.000 | 92 | pass |
| 06 impl | 1.000 | 95 | pass |

The only mid-implementation defect (`LoaderRuntime.loader_id` AttributeError)
was caught and fixed within the same impl sub-sprint, before the full timed
run. No earlier-passing scenario was broken at any later step.
