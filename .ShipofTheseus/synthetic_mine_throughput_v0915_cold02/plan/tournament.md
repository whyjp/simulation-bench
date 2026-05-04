---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-tournament"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-tournament-v0915-cold02
prev_fingerprint: sha256-decisions-v0915-cold02
created_at: 2026-05-04T00:00:12Z
---

# Phase 06 — Multiverse tournament

Two universes evaluated head-to-head (G3 width = 2). Universe-1 wins; its
plan is promoted to `06-plan.md`.

## Universes

| ID | Theme | One-line idea |
|----|-------|---------------|
| universe-1 | **Domain-first** (model.py central) | Truck process drives all events; dispatcher and routing are services to it |
| universe-2 | **Adapter-first** (events.py central) | Event-stream pipeline; truck process emits events into a central dispatcher loop |

## Scoring

| Criterion | Weight | u-1 | u-2 |
|-----------|--------|-----|-----|
| Closeness to SimPy idiom | 0.30 | 0.95 | 0.70 |
| Clarity of truck cycle (auditability) | 0.20 | 0.90 | 0.85 |
| Effort to add new scenario types | 0.15 | 0.80 | 0.75 |
| Risk of subtle resource leak | 0.15 | 0.85 (low) | 0.65 (medium) |
| Cost to implement in budget | 0.20 | 0.90 | 0.75 |
| **Total** | **1.00** | **0.890** | **0.747** |

**Winner: universe-1.** SimPy idiom dominates because the engine *is* a
truck-process driver; the adapter-first universe duplicates that machinery
in user code.

## Carryover from universe-2 (loser)

The event-stream concept is preserved in `mine_sim/io_outputs.py` event
log writer — events are buffered and flushed at end of replication.
