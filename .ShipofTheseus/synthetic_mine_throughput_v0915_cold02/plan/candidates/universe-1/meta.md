---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.16
phase: "06-universe-meta"
project: synthetic_mine_throughput_v0915_cold02
fingerprint: sha256-u1-meta-v0915-cold02
prev_fingerprint: sha256-tournament-v0915-cold02
created_at: 2026-05-04T00:00:13Z
universe: universe-1
status: winner
---

# Universe-1 — Domain-first

Seed: place the SimPy `truck_process` at the centre. Routing, dispatching,
and metrics are services it consumes. The simulation engine itself drives
the event loop; user code stays close to SimPy idioms.

Winning rationale: simplest possible mapping between conceptual model and
code; smallest surface area for resource-leak bugs.
