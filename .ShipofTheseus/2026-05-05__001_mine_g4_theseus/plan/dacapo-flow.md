---
skill_name: shipoftheseus:theseus-orchestrator
skill_version: 0.9.22
phase: "06"
phase_name: dacapo-flow
grade: G4
fingerprint: "P06-dacapo-flow-2026-05-05-001-mine-g4"
prev_fingerprint: "P06-plan-canonical-2026-05-05-001-mine-g4"
created_at: "2026-05-05T00:12:00Z"
---

# Phase 06 — Da Capo flow trace

```mermaid
flowchart TD
  start([phase 06 entry]) --> stepA0[Step A — fan-out width 3 BUDGET-BOUND]
  stepA0 --> u1[universe-1 domain-first]
  stepA0 --> u2[universe-2 resource-first]
  stepA0 --> u3[universe-3 event-first]
  u1 --> stepB[Step B — tournament-01]
  u2 --> stepB
  u3 --> stepB
  stepB --> stepC[Step C — shadow-grade-01.json zero-context]
  stepC --> stepD{Step D — 4-conjunction AND}
  stepD -->|tournament 0.913 < 0.999| stepE{Step E — cap check}
  stepE -->|max_rerun=3 not hit, but BUDGET_BOUND 45min| fallback[★ Sentinel: BUDGET-BOUND fallback]
  fallback --> promote[Step F — promote universe-1]
  promote --> handoff([phase 07 plan-review])
```

## Timeline

| Time | Step | Event | Universe | Score |
| ---- | ---- | ----- | -------- | ----- |
| 00:07 | A | fan-out 3 (fallback from 7) | u1, u2, u3 | — |
| 00:08-10 | A | universe seed-plans | each | — |
| 00:11 | B | tournament-01 weighted | uni1 wins | 0.9132 |
| 00:11 | C | shadow-grade-01 (zero-ctx) | rubric | 96 / 100 |
| 00:11 | D | 4-conjunction check | tournament FAIL, shadow PASS | partial |
| 00:11 | E | cap check | BUDGET-BOUND → fallback | — |
| 00:11 | F | promote universe-1 | uni1 → canonical | 0.9132 |
| 00:12 | G | Da Capo decision | re-fan-out skipped (budget); sprint-loop substitutes | — |

## Sentinels

★ BUDGET-BOUND triggered at Step E. Documented in tournament-01.md `fallback_reason` + this flow. **Not** a violation; an explicit, declared fallback per HARD-RULE 9.f / 9.o.
