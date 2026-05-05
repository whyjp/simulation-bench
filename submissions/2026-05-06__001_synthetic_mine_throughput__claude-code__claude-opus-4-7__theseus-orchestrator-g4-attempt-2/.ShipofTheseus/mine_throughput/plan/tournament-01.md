---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.32
phase: "06-tournament-01"
fingerprint: "tourney-01-g4-attempt2-v1"
prev_fingerprint: "u4-cold-g4-attempt2-v1"
created_at: "2026-05-06T00:11:30Z"
grade: G4
---

# Tournament — Round 1 (4 universes, 6-dimension score)

Strict checklist self-rating; each criterion 0–3.

| Criterion | u1 (canonical SimPy) | u2 (custom scheduler) | u3 (MVA hybrid) | u4 (dispatch agent) |
| --- | --- | --- | --- | --- |
| Prompt fidelity (mandates SimPy + DES) | 3 | 2 | 1 | 3 |
| Capacity-1 mutex correctness | 3 | 2 | 1 | 3 |
| Reproducibility (seeded rng path) | 3 | 3 | 2 | 2 |
| Implementation cost in 45-min budget | 3 | 1 | 2 | 1 |
| Reviewability / clarity | 3 | 1 | 2 | 1 |
| Behavioural-check survival | 3 | 3 | 2 | 1 |
| **Total** | **18** | **12** | **10** | **11** |

## Cross-universe difference set

- u1 uses SimPy idiomatically; u2 hand-rolls a scheduler; u3 escapes DES;
  u4 adds a dispatch optimiser that overrides scenario policy.
- u1 emits per-truck event log naturally; u2 emits via the scheduler emitter;
  u3 emits aggregate metrics only; u4 emits + dispatcher decisions.
- u1 cycle time depends only on physics + capacity-1 contention; u4 cycle
  time depends on the dispatcher's policy.

## Winner

**Universe 1.** Margin: 6 points over runner-up.

Reasoning: u1 is the only candidate that scores 3 on prompt fidelity *and*
implementation cost. u2 is correct but expensive; u3 is off-spec; u4
overrides scenario YAML.

Phase 08 implementation proceeds against universe-1 plan as canonical.
