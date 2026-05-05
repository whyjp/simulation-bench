---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan (universe-3)"
fingerprint: "u3-plan-g4-attempt2-v1"
prev_fingerprint: "u3-meta-g4-attempt2-v1"
created_at: "2026-05-06T00:10:30Z"
grade: G4
universe: 3
---

# Universe 3 — Plan (off-spec, eliminated early)

Off-spec by domain failure pattern: prompt explicitly bans static calculation
models. <!-- budget-truncated -->

Files: u1 + `mine/mva.py`. Diagrams: graph(stations) + sequence(MVA iteration). Interfaces: `mva_solve(network) -> {station: throughput}`. TODO: T-001 scaffold, T-002 MVA solver, T-003 monte-carlo wrapper, T-004 driver. Invariants: stations form a closed network; throughput conserves at all stations. Tests: same as u1. Error: routing not stochastic, deadlock not modelled. Guidance: violates prompt → eliminated.
