---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "04-answers"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-answers-v0915-cold02
prev_fingerprint: sha256-questions-v0915-cold02
created_at: 2026-05-04T00:00:05Z
---

# Phase 04 — Pre-baked answers (autonomy mapping)

| Q | Answer | Source |
|---|--------|--------|
| Q-G1 | **(c) G3 Standard** | Scope: discrete-event simulation, 6 scenarios, ≥30 reps, multiple decision questions, audit trail. Falls between G2 (single-feature) and G4 (cross-cutting/security-critical). |
| Q-D1 | (a) 30 | Scenario YAML explicitly sets `replications: 30`. |
| Q-D2 | (a) shortest_time | `routing.objective: shortest_time` in baseline.yaml. |
| Q-D3 | (a) nearest_available_loader + shortest_expected_cycle_time | Matches `dispatching.policy` and `tie_breaker` in baseline.yaml. |
| Q-D4 | (a) trunc-normal CV 0.10 floor 0.1×base | `travel_time_noise_cv: 0.10` in baseline.yaml. Floor 0.1·base prevents zero/negative noise. |
| Q-D5 | (a) trunc-normal mean/sd from CSV | `loading_time_distribution: normal_truncated`, `dumping_time_distribution: normal_truncated`. |
| Q-D6 | (a) base + scenario_index·1_000_003 + replication | Disjoint stream per scenario per replication; reproducible. |
| Q-D7 | (a) tonnes from dump_end at CRUSH only | Waste dumps explicitly excluded from "ore throughput" goal. |
| Q-D8 | (a) t-distribution CI | Standard for n=30, robust to mild non-normality. |
| Q-D9 | (a) reroute via bypass on open subgraph | Bypass exists (`E15..E17`); allows rerouting; matches `routing.allow_bypass: true`. |

All Q-D1..Q-D9 default to option (a) which corresponds to the scenario YAML
configuration or the most defensible standard practice. No interactive
clarification needed.
