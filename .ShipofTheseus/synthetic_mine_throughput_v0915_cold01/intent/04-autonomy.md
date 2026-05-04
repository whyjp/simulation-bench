---
skill_name: theseus-orchestrator
skill_version: 0.9.15
phase: 04-autonomy
fingerprint: sha256:au04-v0915-cold01
prev_fingerprint: sha256:a04-v0915-cold01
created_at: 2026-05-04T11:17:00Z
---

# Phase 04 — Autonomy contract

Per harness convention, no human interrupts past phase 04. All decisions below are owned by the harness; deviations require explicit `intent/00-violation.md`.

| Decision class | Owner | Notes |
| --- | --- | --- |
| Module decomposition | harness | per phase 06 plan |
| Dependency choice | harness | bound by Q-D2 set |
| RNG seed scheme | harness | `12345 + 1000 × scenario_idx + replication_idx` for the master stream |
| Stochastic distributions | harness | truncated normal for service times, lognormal for travel |
| Dispatch policy implementation | harness | per Q-D7 |
| Edge resource threshold | harness | `capacity ≤ 10 ⇒ simpy.Resource` |
| Drain policy | harness | trucks may finish in-flight cycle up to `shift_end + 30` min |
| Bottleneck reporting | harness | top 5 across {crusher, loaders, capacity-bounded edges} |
| Recommendation grading | harness | A/B/C tags per claim in conceptual_model.md |
| Test coverage | harness | topology / conservation / repro / analytical / schema |
| Token telemetry | harness | not exposed by Claude Code; surface as `unknown` |

Security guard (only legit interrupt past 04): if any `secret-looking` string lands in commits, halt and surface to user. None expected for this benchmark.
