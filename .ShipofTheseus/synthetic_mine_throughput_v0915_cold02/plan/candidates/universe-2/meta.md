---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-universe-meta"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-u2-meta-v0915-cold02
prev_fingerprint: sha256-tournament-v0915-cold02
created_at: 2026-05-04T00:00:16Z
universe: universe-2
status: loser
---

# Universe-2 — Adapter-first

Seed: model the simulation as an event-stream pipeline. A central
`Dispatcher` consumes events from a queue and decides what each truck
does next; trucks emit "ready" events, the dispatcher pushes "go to X"
events.

Why considered: cleaner separation between policy (dispatcher) and
mechanism (truck) — easier to swap dispatch policies later.

Why not chosen: duplicates SimPy's event loop; adds latency and
complexity for the benchmark's single dispatch policy.
