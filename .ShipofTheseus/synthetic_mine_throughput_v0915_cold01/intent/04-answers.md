---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-answers
fingerprint: sha256:a04-v0915-cold01
prev_fingerprint: sha256:q04-v0915-cold01
created_at: 2026-05-04T11:16:45Z
---

# Phase 04 — Answers (auto-mapped from user invocation)

| Q | Answer | Source |
| --- | --- | --- |
| Q-G1 | (c) Standard G3 | matches harness scope |
| Q-D1 | `submissions/2026-05-04__001_synthetic_mine_throughput__claude-code__claude-opus-4-7__shipoftheseus-v0915-cold01/outputs/` | naming taxonomy |
| Q-D2 | Python 3.13 + simpy/numpy/pandas/scipy/networkx/pyyaml | prompt.md "Constraints" |
| Q-D3 | `numpy.random.default_rng(seed)` per (scenario_idx, replication_idx); separate streams per concern | best practice + behavioural-check stability |
| Q-D4 | Bit-stable per seed | prompt.md "Experimental requirements 3" |
| Q-D5 | All six required scenarios, ≥ 30 reps | prompt.md "Required scenarios" |
| Q-D6 | Shortest-time Dijkstra | prompt.md "Routing and dispatching" + baseline.yaml `routing.objective: shortest_time` |
| Q-D7 | Nearest-available-loader, tie-break shortest expected cycle | baseline.yaml `dispatching.policy` |
| Q-D8 | No animation; topology PNG optional, attempt only if time-budget allows | prompt.md "Optional visualisation" |
| Q-D9 | Cold mode — no source lift from v0914; only structure inspection allowed | submission convention |
