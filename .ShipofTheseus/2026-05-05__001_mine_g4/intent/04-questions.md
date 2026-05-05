---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 04-questions
fingerprint: questions-2026-05-05-001-mine-g4
prev_fingerprint: cold-reread-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
---

# 04 — Questions

These are the canonical orchestrator questions. User pre-baked answers in the invocation; this file just documents the questions for fingerprint-chain compliance.

- Q-G1 Grade — confirm forced **G4**.
- Q-D1 Autonomy budget — 45 minutes, no internet, 0 interventions.
- Q-D2 Stack — Python 3 + `simpy`, `numpy`, `pandas`, `pyyaml`. No external services.
- Q-D3 Dispatch policy — `nearest_expected_cycle_time` (queue-aware nearest loader).
- Q-D4 Routing — Dijkstra on travel time, capacity-1 edges modelled as SimPy resources.
- Q-D5 Replications — 30 per scenario.
- Q-D6 Random seed strategy — base seed from scenario YAML + replication index.
- Q-D7 Output target — `submissions/2026-05-05__001_synthetic_mine_throughput__theseus-orchestrator-g4__claude-opus-4-7/outputs/`.
- Q-D8 Audience — external-reviewer (default per Q-D-AUDIENCE).
- Q-D9 Verification — `python harness/measure_run.py` + `python harness/evaluate_submission.py` + zero-context Opus grader via `evaluate-submission` skill.
