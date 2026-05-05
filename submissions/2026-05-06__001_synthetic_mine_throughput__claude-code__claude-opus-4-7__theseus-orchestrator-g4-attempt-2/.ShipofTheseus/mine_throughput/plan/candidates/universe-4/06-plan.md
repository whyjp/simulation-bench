---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-plan (universe-4)"
fingerprint: "u4-plan-g4-attempt2-v1"
prev_fingerprint: "u4-meta-g4-attempt2-v1"
created_at: "2026-05-06T00:10:30Z"
grade: G4
universe: 4
---

# Universe 4 — Plan (loser, off-prompt)

Files: u1 + `mine/dispatcher.py`. Diagrams: same as u1 + dispatcher feedback loop. Interfaces: `dispatcher_decision(state, queues) -> loader_choice`. TODO: T-001..T-008 same as u1 + T-009 dispatcher. Invariants: dispatcher must respect baseline-YAML policy in `baseline` scenario but may diverge in optional `dispatch_optimised` scenario. Tests: same as u1. Error: dispatcher feedback loop diverges → fall back to nearest_available_loader. Guidance: dispatcher overrides override scenario YAML — *off-spec*. Eliminated. <!-- budget-truncated -->
