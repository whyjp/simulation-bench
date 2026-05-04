---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "02-intent-review"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-intent-review-v0915-cold02
prev_fingerprint: sha256-intent-v0915-cold02
created_at: 2026-05-04T00:00:02Z
---

# Phase 02 — Intent Review

## Risks identified in 01-intent.md

| # | Risk | Mitigation |
|---|------|-----------|
| R1 | Misreading `E03_UP capacity=1` as a serial constraint instead of a SimPy `Resource(capacity=1)` | Use a per-edge SimPy `Resource(capacity=int)` only when capacity < 999, otherwise unconstrained. Document in conceptual model. |
| R2 | `ramp_closed` may strand trucks if no alternative path exists | Routing recomputes shortest path on the open subgraph; if no path → `route_blocked` event + truck idles. Detect at scenario start by attempting `nx.shortest_path` for all loader→crusher pairs and warn. |
| R3 | scenario inheritance: `inherits: baseline` requires deep merge, not shallow | Implement deep merge with `edge_overrides` / `node_overrides` / `dump_point_overrides` applied last. |
| R4 | Travel-time noise applied multiplicatively could produce zero/negative times | Apply truncated normal with floor at 0.1·base_time. |
| R5 | Replication seed reuse across scenarios could give correlated noise | Use `seed = base_random_seed * 1009 + scenario_index * 31 + replication` (per-scenario disjoint stream). |
| R6 | Crusher utilisation > 1.0 is impossible — must measure busy_time / shift_length | Track resource busy-time via `Resource.usage` with a wrapper; assert ≤ 1.0 within tolerance. |
| R7 | Tonnes accounted per `dump_end` at CRUSH only — waste dumps must NOT count | Track only `event_type=dump_end and location=CRUSH` toward `total_tonnes_delivered`. |
| R8 | Summary schema requires `loader_utilisation` as object keyed by loader_id | Build dict `{L_N: ..., L_S: ...}`. |

## Acceptance bar (post-review)

- All 8 risks have a coded mitigation in the implementation.
- Conceptual model document explicitly distinguishes assumptions from data
  vs. introduced.
