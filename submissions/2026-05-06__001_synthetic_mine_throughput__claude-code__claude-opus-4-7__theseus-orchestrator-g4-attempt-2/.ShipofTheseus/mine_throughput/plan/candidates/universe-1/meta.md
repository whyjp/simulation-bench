---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan-meta (universe-1)"
fingerprint: "u1-meta-g4-attempt2-v1"
prev_fingerprint: "critique-refreshed-g4-attempt2-v1"
created_at: "2026-05-06T00:10:00Z"
grade: G4
universe: 1
seed_hint: "canonical SimPy resource-graph design"
---

# Universe 1 — meta

The orthodox SimPy design: every truck is a SimPy `Process` running an
infinite `truck_cycle` coroutine; every loader, crusher, and capacity-1 edge
is a `simpy.Resource(capacity=1)`; travel is `yield env.timeout(travel_min)`
inside the resource lock.

**Why it is likely to win:** matches the prompt's mandated "discrete-event
simulation using SimPy" verbatim, models capacity-1 lanes correctly, and
yields a clean event log. No bespoke scheduling layer to tune.
