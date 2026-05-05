---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan-meta (universe-4)"
fingerprint: "u4-meta-g4-attempt2-v1"
prev_fingerprint: "critique-refreshed-g4-attempt2-v1"
created_at: "2026-05-06T00:10:00Z"
grade: G4
universe: 4
seed_hint: "agent-based + dynamic dispatch optimisation"
---

# Universe 4 — meta

Per-truck SimPy processes (like u1) plus a *dispatcher agent* that re-routes
trucks dynamically based on observed queue lengths.

**Why it loses (terse):** baseline YAML *specifies* a static dispatch policy
(`nearest_available_loader`, tie-break `shortest_expected_cycle_time`).
Implementing dispatch optimisation overrides the prompt's spec, complicates
result interpretation, and risks failing the saturation behavioural check.
Loses on prompt-fidelity.
