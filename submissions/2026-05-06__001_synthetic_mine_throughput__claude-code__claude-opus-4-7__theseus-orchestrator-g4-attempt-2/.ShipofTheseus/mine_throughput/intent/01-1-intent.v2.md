---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-1-intent.v2 (refresh-2: post-critique)"
fingerprint: "intent-r2-1-g4-attempt2-v1"
prev_fingerprint: "critique-g4-attempt2-v1"
created_at: "2026-05-06T00:08:00Z"
grade: G4
---

# Refresh-2.1 — Domain richness, post-critique

Critic B confirms: bottleneck shifts by scenario.

- baseline / trucks_8: ramp dominates (100% utilisation expected on E03).
- trucks_4: under-fleet; loader queues low, crusher utilisation low — *idle truck* is bottleneck (not enough fleet).
- trucks_12: ramp + crusher both near saturation.
- ramp_upgrade: ramp is no longer mutex-1, crusher becomes bottleneck.
- crusher_slowdown: crusher dominates (utilisation near 100%).
- ramp_closed: bypass extra distance dominates cycle time; the *route* is the bottleneck.

The model must compute and report this dynamically.
