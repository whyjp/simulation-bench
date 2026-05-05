---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "01-1-intent (refresh-1 sub-1: domain richness)"
fingerprint: "intent-r1-1-g4-attempt2-v1"
prev_fingerprint: "runtime-prereq-g4-attempt2-v1"
created_at: "2026-05-06T00:06:00Z"
grade: G4
---

# Refresh-1.1 — Domain richness

The interview confirmed the domain is open-pit haulage simulation, not a
generic graph throughput problem. The richer domain framing pulls in:

- Truck cycles are *closed loops*: PARK → loader → CRUSH → loader → CRUSH → ...
  with no return-to-PARK except at end-of-shift. The opening dispatch from PARK
  is a special case (cold start; trucks start empty at PARK).
- Loader specialisation: `LOAD_N` (slow, close, μ=6.5) vs `LOAD_S` (fast,
  far, μ=4.5). The dispatch policy `nearest_available_loader` does *not*
  account for service-time, so we expect partial load imbalance — that
  is realistic and matches the YAML.
- The bottleneck is *transport* (the narrow ramp), not loading or dumping.
  Therefore: ramp_upgrade should produce a *measurable* throughput lift,
  whereas trucks_12 should saturate (ramp + crusher cap remain).
- The ramp is a one-lane-each-way pinch with capacity 1 per direction;
  ramp_closed forces the bypass which adds ~700 m and one junction —
  meaningful but not catastrophic.
