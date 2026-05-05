---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan-meta (universe-2)"
fingerprint: "u2-meta-g4-attempt2-v1"
prev_fingerprint: "critique-refreshed-g4-attempt2-v1"
created_at: "2026-05-06T00:10:00Z"
grade: G4
universe: 2
seed_hint: "single-process global scheduler (no per-truck coroutine)"
---

# Universe 2 — meta

A flat scheduler design: a single `simulate(env)` coroutine maintains a global
priority queue of `(time, truck_id, next_state)` events. Trucks are state
machines; the scheduler pops, advances state, requests resources, and pushes
the next event. Resources are still SimPy `Resource` but truck logic is in
the scheduler, not in per-truck processes.

**Why it loses (terse evaluation, full body in plan):** the SimPy idiom is
co-routines; rolling our own scheduler discards the engine's queue/stats
support and complicates capacity-1 hold-time semantics. More code, equal
correctness, harder review.
