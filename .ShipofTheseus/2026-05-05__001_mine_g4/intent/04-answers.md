---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-answers
fingerprint: answers-2026-05-05-001-mine-g4
prev_fingerprint: questions-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Answers

| ID | Answer |
|---|---|
| Q-G1 | G4 (forced by user). |
| Q-D1 | 45 min budget, no internet, 0 interventions. |
| Q-D2 | Python 3 + `simpy`, `numpy`, `pandas`, `pyyaml` (already on PATH). |
| Q-D3 | Dispatch = `nearest_expected_cycle_time` (queue-aware). |
| Q-D4 | Routing = shortest-travel-time Dijkstra; capacity-1 edges as SimPy `Resource(capacity=1)`. |
| Q-D5 | 30 replications per scenario. |
| Q-D6 | `seed = base_random_seed + replication_index`. |
| Q-D7 | Outputs land in `submissions/.../outputs/`. |
| Q-D8 | External-reviewer audience — docstring + why-comment density target ≥ 0.015 / LOC. |
| Q-D9 | `harness/measure_run.py` then `harness/evaluate_submission.py`; final zero-context grader = Opus subagent with `evaluate-submission` skill. |
