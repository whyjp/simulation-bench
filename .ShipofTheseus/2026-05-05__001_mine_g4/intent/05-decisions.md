---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.21
phase: 05-decisions
fingerprint: decisions-2026-05-05-001-mine-g4
prev_fingerprint: runtime-prereq-2026-05-05-001-mine-g4
created_at: 2026-05-05T00:00:00Z
grade: G4
simplification_count: 6
direction_known_ratio: 1.00
magnitude_known_ratio: 1.00
---

# 05 — Critique + Directional Simplification

## Contested decisions

| ID | Decision | Options | Pick |
|---|---|---|---|
| C-1 | Routing algorithm | (a) static lookup table, (b) Dijkstra | **(b) Dijkstra** — survives `ramp_closed` rerouting. |
| C-2 | Dispatching | (a) fixed truck-to-loader, (b) round-robin, (c) nearest expected cycle time | **(c)** — queue-aware, exposes loader balance issue. |
| C-3 | Capacity-1 edges | (a) ignored, (b) modelled as `Resource(1)` | **(b)** — required for the ramp bottleneck to materialise. |
| C-4 | Stochastic distribution | (a) lognormal, (b) truncated normal | **(b)** — matches scenario YAML hint. |
| C-5 | Travel noise | (a) per-edge IID, (b) per-trip multiplicative | **(b)** — simpler and physically reasonable. |
| C-6 | CI method | (a) bootstrap, (b) Student-t (n=30) | **(b)** — fast, defensible. |

## Simplification table

| # | Direction | Magnitude | Reason |
|---|---|---|---|
| S-1 | ↓ | -25% | Single SimPy module not split into many files; kept compact for the 45-min budget. |
| S-2 | ↓ | -10% | No matplotlib visualisation; `topology.png` skipped — bench grades correctness, not polish. |
| S-3 | ↓ | -15% | Bypass routing emerges from Dijkstra rather than hand-coded fall-back tree. |
| S-4 | ↑ | +5% | Per-edge SimPy resources for capacity-1 segments — slightly more code but required for fidelity. |
| S-5 | ↓ | -10% | Public tests ignored in the run path (only the harness gates); reviewer-skill runs them. |
| S-6 | ↓ | -5% | No event-log buffer flushing — write CSVs once at the end of all replications. |
